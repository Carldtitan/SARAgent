"""
Run LabPilot end-to-end across all four mock BOMs.

Resumable: if a case already has artifacts in outputs/, the runner reuses them
instead of re-calling Gemini. This matters because the free tier is capped at
~20 requests/day; if a case fails partway through (e.g. Phase 2 hits the daily
quota), you can fix billing / wait for reset and just re-run this script.

Resolution rules per case (matched by spec_filename in the project JSON):
  - project + matrix + quote all exist  -> skip entirely, load and summarize
  - only project exists                 -> reuse Project, run Phase 2 only
  - nothing exists                      -> run Phase 1 then Phase 2
"""
import json
import time
from pathlib import Path

from config import INPUTS_DIR, OUTPUTS_DIR
from models import CertificationMatrix, Project, Quote
from phase1_intake import run_phase1
from phase2_scoping import run_phase2

# Free-tier Gemini is 5 RPM. We use ~5 calls per case, so pause between cases
# that actually call the API. Cached cases skip the cooldown.
COOLDOWN_BETWEEN_CASES_SEC = 70

CASES = [
    ("FitTrack Mini", "email_fittrack_mini.txt", "bom_fittrack_mini.md"),
    ("EchoNote Speaker", "email_echonote_speaker.txt", "bom_echonote_speaker.md"),
    ("MeshNode Gateway", "email_meshnode_gateway.txt", "bom_meshnode_gateway.md"),
    ("PulsePro Watch", "email_pulsepro_watch.txt", "bom_pulsepro_watch.md"),
]


def _find_existing_artifacts(
    spec_filename: str,
) -> tuple[Project | None, CertificationMatrix | None, Quote | None]:
    """Look in OUTPUTS_DIR for project/matrix/quote artifacts whose source spec
    matches spec_filename. Prefers the most-complete triple if duplicates exist.
    """
    best: tuple[Project | None, CertificationMatrix | None, Quote | None] = (
        None,
        None,
        None,
    )
    best_score = -1
    if not OUTPUTS_DIR.exists():
        return best

    for proj_path in sorted(OUTPUTS_DIR.glob("PRJ-*_project.json")):
        try:
            data = json.loads(proj_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        if data.get("spec_filename") != spec_filename:
            continue

        project = Project.model_validate(data)
        pid = project.project_id
        matrix_path = OUTPUTS_DIR / f"{pid}_matrix.json"
        quote_path = OUTPUTS_DIR / f"{pid}_quote.json"

        matrix = (
            CertificationMatrix.model_validate_json(matrix_path.read_text("utf-8"))
            if matrix_path.exists()
            else None
        )
        quote = (
            Quote.model_validate_json(quote_path.read_text("utf-8"))
            if quote_path.exists()
            else None
        )

        score = (1 if project else 0) + (1 if matrix else 0) + (1 if quote else 0)
        if score > best_score:
            best = (project, matrix, quote)
            best_score = score

    return best


def main():
    OUTPUTS_DIR.mkdir(exist_ok=True)
    summary: list[tuple[str, Project, CertificationMatrix, Quote]] = []
    last_case_called_api = False

    for label, email_file, bom_file in CASES:
        cached_project, cached_matrix, cached_quote = _find_existing_artifacts(bom_file)

        # ---- fully cached case: skip ----
        if cached_project and cached_matrix and cached_quote:
            print()
            print("#" * 64)
            print(f"#  CASE: {label}  [cached, skipping]")
            print("#" * 64)
            print(f"[runner] reusing {cached_project.project_id} from outputs/")
            summary.append((label, cached_project, cached_matrix, cached_quote))
            last_case_called_api = False
            continue

        # ---- about to call the API: respect the rate-limit cooldown ----
        if last_case_called_api:
            print()
            print(
                f"[runner] cooling down {COOLDOWN_BETWEEN_CASES_SEC}s "
                f"to stay under free-tier rate limits..."
            )
            time.sleep(COOLDOWN_BETWEEN_CASES_SEC)

        print()
        print("#" * 64)
        print(f"#  CASE: {label}")
        print("#" * 64)

        # ---- Phase 1: reuse cached project if we have one ----
        if cached_project:
            print(
                f"[runner] reusing existing Phase 1 result "
                f"{cached_project.project_id} (project.json already on disk)"
            )
            project = cached_project
        else:
            project = run_phase1(
                email_path=INPUTS_DIR / email_file,
                spec_path=INPUTS_DIR / bom_file,
            )
            (OUTPUTS_DIR / f"{project.project_id}_project.json").write_text(
                project.model_dump_json(indent=2), encoding="utf-8"
            )

        # ---- Phase 2: always re-run (we only get here if matrix or quote missing) ----
        matrix, quote = run_phase2(project, INPUTS_DIR / bom_file)
        (OUTPUTS_DIR / f"{project.project_id}_matrix.json").write_text(
            matrix.model_dump_json(indent=2), encoding="utf-8"
        )
        (OUTPUTS_DIR / f"{project.project_id}_quote.json").write_text(
            quote.model_dump_json(indent=2), encoding="utf-8"
        )

        summary.append((label, project, matrix, quote))
        last_case_called_api = True

    print()
    print("=" * 84)
    print(
        f"{'CASE':<22} {'PROJECT':<15} {'TESTS':>6} {'JURIS':>6} "
        f"{'QUOTE (USD)':>15} {'WEEKS':>6}"
    )
    print("-" * 84)
    for label, project, matrix, quote in summary:
        print(
            f"{label:<22} {project.project_id:<15} "
            f"{len(matrix.requirements):>6} "
            f"{len(project.target_jurisdictions):>6} "
            f"${quote.total_usd:>13,.0f} "
            f"{quote.estimated_calendar_weeks:>6}"
        )
    print("=" * 84)
    print()
    print(f"All artifacts saved to {OUTPUTS_DIR}")


if __name__ == "__main__":
    main()
