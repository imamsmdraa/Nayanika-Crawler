import re
from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class DetectionResult:
    category_candidates: list[str]
    matched_indicators: list[str]
    evidence_excerpts: list[str]
    confidence_score: float
    analysis_timestamp: str
    review_recommendation: str


RULES = {
    "online_gambling": ([
        "slot", "casino", "betting", "sportsbook", "deposit", "odds",
        "taruhan", "judi", "slot online",
    ], "Gunakan verifikasi manual pada promosi taruhan atau deposit."),
    "online_scam": ([
        "guaranteed return", "risk free", "double your money",
        "jamin untung", "tanpa risiko", "keuntungan pasti",
    ], "Periksa bukti legalitas dan klaim keuntungan yang tidak realistis."),
    "illegal_lending": ([
        "instant loan", "quick cash", "pinjaman cepat", "bunga harian",
        "tanpa verifikasi", "payday loan",
    ], "Periksa izin, syarat pinjaman, dan praktik penagihan."),
    "phishing": ([
        "verify account", "login now", "password reset", "bank login",
        "verifikasi akun", "masuk akun", "kata sandi",
    ], "Bandingkan domain dan brand resmi sebelum menyimpulkan phishing."),
}


def detect_risk(text: str, metadata: str = "") -> DetectionResult:
    combined = f"{text}\n{metadata}".lower()
    candidates: list[str] = []
    indicators: list[str] = []
    excerpts: list[str] = []
    for category, (keywords, _) in RULES.items():
        matches = [keyword for keyword in keywords if re.search(rf"\b{re.escape(keyword)}\b", combined)]
        if matches:
            candidates.append(category)
            indicators.extend(matches)
            for match in matches[:3]:
                position = combined.find(match)
                excerpt = combined[max(0, position - 45):position + len(match) + 45].strip()
                excerpts.append(excerpt)

    confidence = min(0.9, 0.25 * len(candidates) + 0.05 * len(indicators))
    if not candidates:
        recommendation = "Inconclusive - evidence insufficient"
    elif len(candidates) == 1 and len(indicators) >= 2:
        recommendation = "Needs human review"
    else:
        recommendation = "Needs human review"
    return DetectionResult(
        category_candidates=candidates,
        matched_indicators=indicators,
        evidence_excerpts=list(dict.fromkeys(excerpts)),
        confidence_score=round(confidence, 2),
        analysis_timestamp=datetime.now(timezone.utc).isoformat(),
        review_recommendation=recommendation,
    )
