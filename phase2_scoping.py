"""
Phase 2 — Pre-test scoping & quoting.

Given a Project + the device spec, classifies the device, fans out FCC + ISED
sub-agents in parallel, and builds a certification matrix and a quote.
"""
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from google.genai import types

from config import (
    ADMIN_FEE_USD,
    LAB_RATE_USD_PER_HOUR,
    MODEL,
    OUTPUTS_DIR,
    ROBOT_RATE_USD_PER_HOUR,
    SKILLS_DIR,
)
from gemini import client
from models import (
    CertificationMatrix,
    DeviceClassification,
    Project,
    Quote,
    QuoteLine,
    TestRequirement,
)


def _load_skill(name: str) -> str:
    return (SKILLS_DIR / name).read_text(encoding="utf-8")


# ---------- Step 1: device classifier ----------


CLASSIFIER_SCHEMA = {
    "type": "object",
    "properties": {
        "device_name": {"type": "string"},
        "fcc_id": {"type": "string"},
        "applicant": {"type": "string"},
        "equipment_class": {"type": "string"},
        "radios": {"type": "array", "items": {"type": "string"}},
        "frequency_bands_mhz": {"type": "array", "items": {"type": "string"}},
        "modulations": {"type": "array", "items": {"type": "string"}},
        "max_tx_power_dbm": {"type": "number"},
        "is_portable": {"type": "boolean"},
        "is_body_worn": {"type": "boolean"},
        "has_battery": {"type": "boolean"},
        "notes": {"type": "string"},
    },
    "required": [
        "device_name",
        "applicant",
        "equipment_class",
        "radios",
        "frequency_bands_mhz",
        "is_portable",
        "is_body_worn",
        "has_battery",
    ],
}


def _spec_part(spec_path: Path):
    """Return a Gemini content part for a spec file (PDF or markdown)."""
    suffix = spec_path.suffix.lower()
    if suffix == ".pdf":
        return types.Part.from_bytes(
            data=spec_path.read_bytes(), mime_type="application/pdf"
        )
    if suffix in {".md", ".txt"}:
        text = spec_path.read_text(encoding="utf-8")
        return f"Hardware spec / BOM ({spec_path.name}):\n\n{text}"
    raise ValueError(f"Unsupported spec file type: {spec_path.suffix}")


def classify_device(
    project: Project, spec_path: Path
) -> DeviceClassification:
    print("[phase 2] Classifying device...")
    skill = _load_skill("device-classification.md")
    response = client.models.generate_content(
        model=MODEL,
        contents=[
            f"Project: {project.device_name} for {project.applicant}\n\n",
            "Device classification skill:\n\n" + skill,
            _spec_part(spec_path),
            "Classify this device. Return JSON matching the schema.",
        ],
        config={
            "response_mime_type": "application/json",
            "response_schema": CLASSIFIER_SCHEMA,
        },
    )
    return DeviceClassification(**json.loads(response.text))


# ---------- Step 2: jurisdiction sub-agents (run in parallel) ----------


JURISDICTION_SCHEMA = {
    "type": "object",
    "properties": {
        "requirements": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "jurisdiction": {"type": "string", "enum": ["FCC", "ISED"]},
                    "radio": {"type": "string"},
                    "test_name": {"type": "string"},
                    "standard": {"type": "string"},
                    "procedure": {"type": "string"},
                    "estimated_lab_hours": {"type": "number"},
                    "estimated_robot_hours": {"type": "number"},
                    "rationale": {"type": "string"},
                },
                "required": [
                    "jurisdiction",
                    "radio",
                    "test_name",
                    "standard",
                    "estimated_lab_hours",
                    "rationale",
                ],
            },
        }
    },
    "required": ["requirements"],
}


JURISDICTION_SKILLS = {
    "FCC": ["fcc-part-15.md", "fcc-kdb-447498-sar.md"],
    "ISED": ["ised-rss-247.md", "ised-rss-102-sar.md"],
}


def run_jurisdiction_agent(
    name: str, classification: DeviceClassification
) -> list[TestRequirement]:
    skill_files = JURISDICTION_SKILLS[name]
    skills = "\n\n---\n\n".join(_load_skill(f) for f in skill_files)
    started = time.time()
    print(f"[phase 2]   {name} sub-agent: starting...")
    response = client.models.generate_content(
        model=MODEL,
        contents=[
            f"You are the {name} jurisdiction sub-agent for LabPilot. "
            f"Read the device classification and the skill file(s). "
            f"Return the list of {name}-required tests for this device.\n",
            f"Device classification:\n{classification.model_dump_json(indent=2)}\n",
            "Skill files:\n\n" + skills,
            "Return JSON matching the schema. For each test, cite the exact rule "
            "paragraph or KDB number in the `standard` and (where applicable) "
            "`procedure` fields. Do not invent rules.",
        ],
        config={
            "response_mime_type": "application/json",
            "response_schema": JURISDICTION_SCHEMA,
        },
    )
    data = json.loads(response.text)
    reqs = [TestRequirement(**r) for r in data["requirements"]]
    elapsed = time.time() - started
    print(
        f"[phase 2]   {name} sub-agent: done in {elapsed:.1f}s — {len(reqs)} tests"
    )
    return reqs


def run_jurisdictions_parallel(
    classification: DeviceClassification, jurisdictions: list[str]
) -> list[TestRequirement]:
    print(f"[phase 2] Fanning out to {len(jurisdictions)} jurisdiction sub-agents in parallel...")
    all_reqs: list[TestRequirement] = []
    with ThreadPoolExecutor(max_workers=max(1, len(jurisdictions))) as pool:
        futures = [
            pool.submit(run_jurisdiction_agent, j, classification)
            for j in jurisdictions
        ]
        for f in futures:
            all_reqs.extend(f.result())
    return all_reqs


# ---------- Step 3: quote builder (deterministic, no LLM) ----------


def build_quote(project_id: str, matrix: CertificationMatrix) -> Quote:
    lines: list[QuoteLine] = []
    for r in matrix.requirements:
        lab_subtotal = r.estimated_lab_hours * LAB_RATE_USD_PER_HOUR
        robot_subtotal = r.estimated_robot_hours * ROBOT_RATE_USD_PER_HOUR
        lines.append(
            QuoteLine(
                description=f"[{r.jurisdiction}] {r.radio} — {r.test_name}",
                hours=r.estimated_lab_hours + r.estimated_robot_hours,
                rate_usd_per_hour=LAB_RATE_USD_PER_HOUR,
                subtotal_usd=lab_subtotal + robot_subtotal,
            )
        )
    subtotal = sum(line.subtotal_usd for line in lines)
    total = subtotal + ADMIN_FEE_USD
    weeks = max(6, int(subtotal / 15000))
    return Quote(
        project_id=project_id,
        lines=lines,
        subtotal_usd=subtotal,
        admin_fee_usd=ADMIN_FEE_USD,
        total_usd=total,
        estimated_calendar_weeks=weeks,
    )


# ---------- Orchestrator ----------


def run_phase2(
    project: Project, spec_path: Path
) -> tuple[CertificationMatrix, Quote]:
    classification = classify_device(project, spec_path)
    print(f"[phase 2] Classified as: {classification.equipment_class}")
    print(f"[phase 2] Radios:        {', '.join(classification.radios)}")
    print(
        f"[phase 2] Portable: {classification.is_portable} | "
        f"Body-worn: {classification.is_body_worn}"
    )

    requirements = run_jurisdictions_parallel(
        classification, project.target_jurisdictions
    )
    matrix = CertificationMatrix(
        project_id=project.project_id,
        device_name=project.device_name,
        requirements=requirements,
    )
    quote = build_quote(project.project_id, matrix)

    print(f"[phase 2] Total tests: {len(requirements)}")
    print(
        f"[phase 2] Quote: ${quote.total_usd:,.2f} over "
        f"~{quote.estimated_calendar_weeks} weeks"
    )

    return matrix, quote


if __name__ == "__main__":
    OUTPUTS_DIR.mkdir(exist_ok=True)
    project_files = sorted(OUTPUTS_DIR.glob("PRJ-*_project.json"))
    if not project_files:
        print("No project found. Run phase 1 first: python phase1_intake.py")
        sys.exit(1)
    project = Project.model_validate_json(
        project_files[-1].read_text(encoding="utf-8")
    )
    matrix, quote = run_phase2(project, Path("sar_report.pdf"))  # legacy demo path

    matrix_path = OUTPUTS_DIR / f"{project.project_id}_matrix.json"
    quote_path = OUTPUTS_DIR / f"{project.project_id}_quote.json"
    matrix_path.write_text(matrix.model_dump_json(indent=2), encoding="utf-8")
    quote_path.write_text(quote.model_dump_json(indent=2), encoding="utf-8")
    print(f"[phase 2] Saved -> {matrix_path}")
    print(f"[phase 2] Saved -> {quote_path}")
    sys.exit(0)
