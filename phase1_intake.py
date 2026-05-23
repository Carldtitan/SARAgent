"""
Phase 1 — Project intake.

Reads a client email + attached hardware spec PDF, produces a Project record.
"""
import json
import sys
import uuid
from pathlib import Path

from google.genai import types

from config import INPUTS_DIR, MODEL, OUTPUTS_DIR
from gemini import client
from models import Project

SYSTEM_PROMPT = """You are LabPilot, a wireless certification project intake agent.
Read the client email and attached hardware spec / FCC test report and extract the
project metadata.

Be conservative: if a field is not stated explicitly in the email or document,
leave it null or empty. Do not invent applicant names or contact info.

Target jurisdictions must be one or more of: "FCC" (United States), "ISED" (Canada).
Only include a jurisdiction if the email explicitly mentions it or its country.
"""


SCHEMA = {
    "type": "object",
    "properties": {
        "device_name": {"type": "string"},
        "device_codename": {"type": "string"},
        "applicant": {"type": "string"},
        "contact_name": {"type": "string"},
        "contact_email": {"type": "string"},
        "target_jurisdictions": {
            "type": "array",
            "items": {"type": "string", "enum": ["FCC", "ISED"]},
        },
    },
    "required": ["device_name", "applicant", "target_jurisdictions"],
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


def run_phase1(email_path: Path, spec_path: Path) -> Project:
    email_text = email_path.read_text(encoding="utf-8")
    spec_part = _spec_part(spec_path)
    spec_size = (
        spec_path.stat().st_size
        if spec_path.suffix.lower() == ".pdf"
        else len(spec_path.read_text(encoding="utf-8"))
    )
    spec_unit = "bytes" if spec_path.suffix.lower() == ".pdf" else "chars"

    print(
        f"[phase 1] Loaded email ({len(email_text)} chars) and "
        f"{spec_path.name} ({spec_size:,} {spec_unit})."
    )
    print("[phase 1] Asking Gemini to extract project metadata...")

    response = client.models.generate_content(
        model=MODEL,
        contents=[
            "Client intake email:\n\n" + email_text,
            spec_part,
            "Extract the project metadata as JSON.",
        ],
        config={
            "system_instruction": SYSTEM_PROMPT,
            "response_mime_type": "application/json",
            "response_schema": SCHEMA,
        },
    )

    extracted = json.loads(response.text)
    project = Project(
        project_id=f"PRJ-{uuid.uuid4().hex[:8].upper()}",
        spec_filename=spec_path.name,
        raw_email=email_text,
        **extracted,
    )

    print(
        f"[phase 1] Created project {project.project_id} "
        f"for '{project.device_name}' ({project.applicant})."
    )
    print(
        f"[phase 1] Target jurisdictions: "
        f"{', '.join(project.target_jurisdictions)}"
    )
    return project


if __name__ == "__main__":
    OUTPUTS_DIR.mkdir(exist_ok=True)
    project = run_phase1(
        email_path=INPUTS_DIR / "sample_email.txt",
        spec_path=Path("sar_report.pdf"),
    )
    out_path = OUTPUTS_DIR / f"{project.project_id}_project.json"
    out_path.write_text(project.model_dump_json(indent=2), encoding="utf-8")
    print(f"[phase 1] Saved -> {out_path}")
    sys.exit(0)
