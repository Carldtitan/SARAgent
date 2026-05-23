# LabPilot

End-to-end automation of a wireless certification project.

## Built so far

- **Phase 1 — Intake.** Reads a client email + hardware spec PDF, creates a
  `Project` record.
- **Phase 2 — Scoping.** Classifies the device, fans out FCC + ISED jurisdiction
  sub-agents in parallel, builds a certification matrix and a quote.

## Folder layout

```
labpilot/
  config.py            # model name, paths, lab pricing
  models.py            # Pydantic data shapes between phases
  gemini.py            # shared Gemini client
  phase1_intake.py     # email + spec  ->  Project
  phase2_scoping.py    # Project + spec -> Matrix + Quote
  run.py               # phase 1 -> phase 2 end to end
  test.py              # original Phase-0 sanity check
  inputs/
    sample_email.txt
  outputs/             # generated JSON artifacts
  skills/
    device-classification.md
    fcc-part-15.md
    fcc-kdb-447498-sar.md
    ised-rss-247.md
    ised-rss-102-sar.md
  .env                 # GEMINI_API_KEY=...
  sar_report.pdf       # the device spec stand-in
```

## Run

Open a terminal in this folder, activate the venv:

```
cd "c:\Users\REDACTED\Downloads\Hack\labpilot"
venv\Scripts\activate
```

End to end:

```
python run.py
```

Or step by step:

```
python phase1_intake.py
python phase2_scoping.py
```

Outputs land in `outputs/`:

- `PRJ-XXXXXXXX_project.json`  — phase 1
- `PRJ-XXXXXXXX_matrix.json`   — phase 2 certification matrix
- `PRJ-XXXXXXXX_quote.json`    — phase 2 quote

## Switching to Gemini 3.5 Flash

Once your hackathon credits are provisioned, edit `config.py`:

```python
MODEL = "gemini-3.5-flash"
```
