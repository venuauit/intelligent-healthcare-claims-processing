
from typing import Literal
from pydantic import BaseModel


class Patient(BaseModel):
    name: str | None
    date_of_birth: str | None
    sex: str | None
    account_number: str | None
    medical_record_number: str | None


class Insurance(BaseModel):
    insured_name: str | None
    insured_id: str | None
    payer_name: str | None
    policy_number: str | None


class Provider(BaseModel):
    billing_provider_name: str | None
    billing_provider_npi: str | None


class Diagnosis(BaseModel):
    pointer: str | None
    code: str


class ServiceLine(BaseModel):
    service_from_date: str | None
    service_to_date: str | None
    procedure_code: str | None
    revenue_code: str | None
    place_of_service: str | None
    diagnosis_pointer: str | None
    units: str | None
    charge: str | None


class Admission(BaseModel):
    admission_date: str | None
    statement_from_date: str | None
    statement_to_date: str | None
    discharge_status: str | None
    type_of_bill: str | None


class Billing(BaseModel):
    total_charge: str | None
    amount_paid: str | None
    currency: Literal["USD"]


class HealthcareClaim(BaseModel):
    document_type: Literal["CMS-1500", "UB-04", "Unknown"]
    claim_type: Literal["Professional", "Institutional", "Unknown"]
    patient: Patient
    insurance: Insurance
    provider: Provider
    diagnosis_codes: list[Diagnosis]
    service_lines: list[ServiceLine]
    admission: Admission
    billing: Billing
    extraction_warnings: list[str]
