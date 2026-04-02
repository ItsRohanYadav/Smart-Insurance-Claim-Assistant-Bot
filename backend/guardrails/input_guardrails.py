"""Project-specific input guardrails for the insurance assistant."""
from dataclasses import dataclass
import re


_PROFANITY_PATTERNS = [
    r"\bfuck(?:ing|er|ed)?\b",
    r"\bshit(?:ty)?\b",
    r"\bbitch(?:es)?\b",
    r"\bbastard(?:s)?\b",
    r"\basshole(?:s)?\b",
    r"\bdick(?:head)?s?\b",
    r"\bcunt(?:s)?\b",
    r"\bmotherf(?:ucker|uker|er)\b",
]

_INSURANCE_KEYWORDS = {
    "insurance", "claim", "claims", "policy", "employee", "employee id", "ltm",
    "hospital", "admission", "discharge", "diagnosis", "bill", "amount",
    "cashless", "reimbursement", "sum insured", "coverage", "cover",
    "application", "application no", "claim status", "tracker", "track",
    "fraud", "payout", "insurer", "premium", "room rent", "document",
    "documents", "dependent", "hr", "nivabupa", "star-health", "star health",
    "cgtli",
}

_OFF_TOPIC_KEYWORDS = {
    "weather", "temperature", "rain", "sports", "cricket", "football", "soccer",
    "movie", "movies", "song", "songs", "music", "recipe", "recipes", "cooking",
    "politics", "election", "president", "prime minister", "stock", "stocks",
    "crypto", "bitcoin", "joke", "jokes", "meme", "memes", "dating", "astrology",
    "horoscope", "travel", "vacation", "holiday", "game", "games", "code",
    "programming", "python", "javascript",
}

_FLOW_KEYWORDS = {
    "hi", "hello", "hey", "help", "start", "continue", "proceed", "yes", "no",
    "ok", "okay", "sure", "submit", "confirm", "edit", "change", "wrong",
    "correct", "my", "me",
}


@dataclass
class GuardrailResult:
    allowed: bool
    category: str = "allowed"
    response: str | None = None


def _normalize(text: str) -> str:
    lowered = text.lower().strip()
    return re.sub(r"[^a-z0-9\s\-]", " ", lowered)


def _contains_profanity(text: str) -> bool:
    return any(re.search(pattern, text) for pattern in _PROFANITY_PATTERNS)


def _contains_any(text: str, keywords: set[str]) -> bool:
    return any(keyword in text for keyword in keywords)


def _looks_like_claim_details(text: str) -> bool:
    detail_signals = [
        r"\bltm\d{3}\b",
        r"\bltm-clm-\d{6}-\d{4}\b",
        r"\b\d{4}-\d{2}-\d{2}\b",
        r"\b(?:cashless|reimbursement)\b",
        r"\b(?:rs|inr|₹)\s*\d+",
        r"\b(?:patient|hospital|diagnosis|admission|discharge|room)\b",
    ]
    return any(re.search(pattern, text) for pattern in detail_signals)


def evaluate_user_message(message: str, stage: str = "") -> GuardrailResult:
    """Classify a user message for profanity and project relevance."""
    normalized = _normalize(message)

    if not normalized:
        return GuardrailResult(
            allowed=False,
            category="empty",
            response=(
                "Please send a short message about your insurance claim, policy, "
                "employee ID, or claim status so I can help."
            ),
        )

    if _contains_profanity(normalized):
        return GuardrailResult(
            allowed=False,
            category="profanity",
            response=(
                "I can help with LTM insurance claims and policy questions, but I "
                "can't continue with abusive language. Please rephrase and I will help."
            ),
        )

    if _contains_any(normalized, _INSURANCE_KEYWORDS) or _looks_like_claim_details(normalized):
        return GuardrailResult(allowed=True)

    if _contains_any(normalized, _OFF_TOPIC_KEYWORDS):
        return GuardrailResult(
            allowed=False,
            category="irrelevant",
            response=(
                "I’m focused on LTM health insurance support only. I can help with "
                "filing a claim, checking policy details, tracking an application, "
                "or understanding claim rules."
            ),
        )

    active_claim_stages = {"COLLECT_CLAIM_DETAILS", "REVIEW_AND_SUBMIT", "CLAIM_SUBMITTED", "SHOW_POLICY_CARD"}
    if stage in active_claim_stages and (_contains_any(normalized, _FLOW_KEYWORDS) or len(normalized.split()) <= 8):
        return GuardrailResult(allowed=True)

    if _contains_any(normalized, _FLOW_KEYWORDS):
        return GuardrailResult(allowed=True)

    return GuardrailResult(allowed=True)
