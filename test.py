"""
LabPilot — first test
Reads sar_report.pdf, sends it to Gemini Flash, and prints structured metadata.
"""

import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load GEMINI_API_KEY from .env
load_dotenv()

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    raise RuntimeError(
        "GEMINI_API_KEY not found. Check that .env exists in this folder "
        "and contains a line like: GEMINI_API_KEY=AIzaSy..."
    )

client = genai.Client(api_key=REDACTED

# Read the SAR report PDF
with open("sar_report.pdf", "rb") as f:
    pdf_bytes = f.read()

print(f"Loaded sar_report.pdf ({len(pdf_bytes):,} bytes). Sending to Gemini...\n")

# Structured-output schema
schema = {
    "type": "object",
    "properties": {
        "device_name": {"type": "string"},
        "fcc_id": {"type": "string"},
        "applicant": {"type": "string"},
        "frequency_bands": {
            "type": "array",
            "items": {"type": "string"},
        },
        "modulation_modes": {
            "type": "array",
            "items": {"type": "string"},
        },
        "test_lab": {"type": "string"},
        "test_date": {"type": "string"},
        "max_sar_value_w_per_kg": {"type": "number"},
    },
    "required": ["device_name", "fcc_id", "frequency_bands"],
}

response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=[
        types.Part.from_bytes(data=pdf_bytes, mime_type="application/pdf"),
        "Extract the key metadata from this FCC SAR test report. "
        "Return JSON matching the schema. If a field cannot be determined "
        "from the document, use null or an empty list rather than guessing.",
    ],
    config={
        "response_mime_type": "application/json",
        "response_schema": schema,
    },
)

print("Gemini response:")
print(response.text)
