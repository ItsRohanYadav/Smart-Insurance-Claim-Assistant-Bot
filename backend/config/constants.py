"""Application constants."""

INSURANCE_COMPANIES = {
    "N": "NIVABUPA",
    "S": "STAR-HEALTH",
    "C": "CGTLI"
}

COMPANY_HELPLINES = {
    "NIVABUPA": "1800-209-5858",
    "STAR-HEALTH": "1800-425-2255",
    "CGTLI": "1800-102-4488"
}

COMPANY_EMAILS = {
    "NIVABUPA": "claims@nivabupa.com",
    "STAR-HEALTH": "claimssupport@starhealth.in",
    "CGTLI": "claims@cgtli.co.in"
}

LTM_HR_EMAIL = "hr-insurance@ltm.com"
LTM_HR_PHONE = "080-4001-5000 Ext 2034"

CLAIM_STATUSES = ["UNDER_REVIEW", "DOCS_PENDING", "APPROVED", "PARTIAL_APPROVED", "REJECTED", "PAYMENT_PROCESSED"]

CLAIM_AGENTS = [
    {"name": "Rajesh Kumar", "id": "AGT001", "specialization": "NIVABUPA"},
    {"name": "Sunita Sharma", "id": "AGT002", "specialization": "STAR-HEALTH"},
    {"name": "Anand Pillai", "id": "AGT003", "specialization": "CGTLI"},
    {"name": "Meera Joshi", "id": "AGT004", "specialization": "ALL"},
]
