"""End-to-end runner: phase 1 -> phase 2."""
from pathlib import Path

from config import INPUTS_DIR, OUTPUTS_DIR
from phase1_intake import run_phase1
from phase2_scoping import run_phase2


def main():
    OUTPUTS_DIR.mkdir(exist_ok=True)
    project = run_phase1(
        email_path=INPUTS_DIR / "sample_email.txt",
        spec_pdf_path=Path("sar_report.pdf"),
    )
    (OUTPUTS_DIR / f"{project.project_id}_project.json").write_text(
        project.model_dump_json(indent=2), encoding="utf-8"
    )

    matrix, quote = run_phase2(project, Path("sar_report.pdf"))
    (OUTPUTS_DIR / f"{project.project_id}_matrix.json").write_text(
        matrix.model_dump_json(indent=2), encoding="utf-8"
    )
    (OUTPUTS_DIR / f"{project.project_id}_quote.json").write_text(
        quote.model_dump_json(indent=2), encoding="utf-8"
    )

    print()
    print("=" * 64)
    print(f"Project:   {project.project_id} — {project.device_name}")
    print(
        f"Tests:     {len(matrix.requirements)} across "
        f"{len(project.target_jurisdictions)} jurisdictions "
        f"({', '.join(project.target_jurisdictions)})"
    )
    print(f"Quote:     ${quote.total_usd:,.2f}")
    print(f"Timeline:  ~{quote.estimated_calendar_weeks} weeks")
    print("=" * 64)
    print()
    print(f"Artifacts in {OUTPUTS_DIR}:")
    for p in sorted(OUTPUTS_DIR.glob(f"{project.project_id}_*.json")):
        print(f"  - {p.name}")


if __name__ == "__main__":
    main()
