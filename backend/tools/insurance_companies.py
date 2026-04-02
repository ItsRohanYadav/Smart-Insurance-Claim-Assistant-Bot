"""Insurance companies information store."""

INSURANCE_COMPANIES_DATA = {
    "NIVABUPA": {
        "full_name": "Niva Bupa Health Insurance",
        "logo_color": "#E31E24",
        "tagline": "Health First, Always",
        "helpline": "1800-209-5858",
        "email": "claims@nivabupa.com",
        "website": "www.nivabupa.com",
        "network_hospitals": "10,000+",
        "cashless_turnaround": "2-4 hours",
        "claim_settlement_ratio": "91.6%",
        "strengths": [
            "Large network hospitals",
            "Quick cashless approval",
            "No room rent sub-limits on ICU",
            "Covers AYUSH partially",
        ],
        "key_features": {
            "pre_hospitalization": "30 days",
            "post_hospitalization": "60 days",
            "pre_existing_waiting": "3 years",
            "initial_waiting": "30 days",
            "claim_submission_window": "15 days",
            "processing_time": "30 days",
        },
        "tpa": "Dedicated in-house claims team",
        "contact_person_at_ltm": "Ms. Anita Singh",
        "contact_ext": "Ext 2034",
    },
    "STAR-HEALTH": {
        "full_name": "Star Health and Allied Insurance",
        "logo_color": "#FDB913",
        "tagline": "Kal Bhi, Aaj Bhi",
        "helpline": "1800-425-2255",
        "email": "claimssupport@starhealth.in",
        "website": "www.starhealth.in",
        "network_hospitals": "14,000+",
        "cashless_turnaround": "2-6 hours",
        "claim_settlement_ratio": "88.4%",
        "strengths": [
            "Largest network in India",
            "OPD coverage (₹5,000/year)",
            "Automatic sum insured recharge",
            "Cumulative bonus for claim-free years",
        ],
        "key_features": {
            "pre_hospitalization": "30 days",
            "post_hospitalization": "60 days",
            "pre_existing_waiting": "4 years",
            "initial_waiting": "30 days",
            "claim_submission_window": "15 days",
            "processing_time": "7-14 working days",
            "copayment_non_network": "20%",
            "opd_benefit": "₹5,000/year",
        },
        "tpa": "Star Health in-house",
        "contact_person_at_ltm": "Mr. Deepak Rao",
        "contact_ext": "Ext 2035",
    },
    "CGTLI": {
        "full_name": "Care Group & Total Life Insurance",
        "logo_color": "#00A651",
        "tagline": "Care Beyond Coverage",
        "helpline": "1800-102-4488",
        "whatsapp": "9900112233",
        "email": "claims@cgtli.co.in",
        "website": "www.cgtli.co.in",
        "network_hospitals": "8,500+",
        "cashless_turnaround": "1 hour (emergency)",
        "claim_settlement_ratio": "93.2%",
        "strengths": [
            "Shortest pre-existing waiting period (2 years)",
            "Mental health coverage",
            "AYUSH coverage (25% of SI)",
            "International emergency coverage",
            "Domiciliary hospitalization",
        ],
        "key_features": {
            "pre_hospitalization": "60 days",
            "post_hospitalization": "90 days",
            "pre_existing_waiting": "2 years",
            "initial_waiting": "30 days",
            "claim_submission_window": "20 days",
            "processing_time": "15 working days",
            "mental_health": "₹50,000/year",
            "ayush_coverage": "25% of Sum Insured",
            "international_emergency": "₹5 Lakhs",
        },
        "tpa": "CGTLI Care TPA",
        "contact_person_at_ltm": "Ms. Kavya Reddy",
        "contact_ext": "Ext 2036",
    },
}


def get_company_info(company_name: str) -> dict | None:
    """Get full insurance company details."""
    return INSURANCE_COMPANIES_DATA.get(company_name.upper())


def get_all_companies() -> dict:
    """Get all companies summary."""
    return INSURANCE_COMPANIES_DATA
