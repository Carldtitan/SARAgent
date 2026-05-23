"""Pydantic data models passed between phases."""
from typing import Literal

from pydantic import BaseModel


# ==== Phase 1 ====


class Project(BaseModel):
    """A wireless certification project, created from the client intake email."""

    project_id: str
    device_name: str
    device_codename: str | None = None
    applicant: str
    contact_name: str | None = None
    contact_email: str | None = None
    target_jurisdictions: list[Literal["FCC", "ISED"]]
    spec_filename: str
    raw_email: str


# ==== Phase 2 ====


class DeviceClassification(BaseModel):
    """What the device is, technically — drives the jurisdiction sub-agents."""

    device_name: str
    fcc_id: str | None = None
    applicant: str
    equipment_class: str
    radios: list[str]
    frequency_bands_mhz: list[str]
    modulations: list[str]
    max_tx_power_dbm: float | None = None
    is_portable: bool
    is_body_worn: bool
    has_battery: bool
    notes: str | None = None


class TestRequirement(BaseModel):
    """One test that must be performed for the device to ship in a jurisdiction."""

    jurisdiction: Literal["FCC", "ISED"]
    radio: str
    test_name: str
    standard: str
    procedure: str | None = None
    estimated_lab_hours: float
    estimated_robot_hours: float = 0.0
    rationale: str


class CertificationMatrix(BaseModel):
    project_id: str
    device_name: str
    requirements: list[TestRequirement]


class QuoteLine(BaseModel):
    description: str
    hours: float
    rate_usd_per_hour: float
    subtotal_usd: float


class Quote(BaseModel):
    project_id: str
    lines: list[QuoteLine]
    subtotal_usd: float
    admin_fee_usd: float
    total_usd: float
    estimated_calendar_weeks: int
