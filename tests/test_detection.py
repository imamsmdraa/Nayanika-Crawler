from detection.rules import detect_risk


def test_detection_requires_matched_evidence() -> None:
    result = detect_risk("Informasi umum tentang cuaca")
    assert result.category_candidates == []
    assert result.review_recommendation.startswith("Inconclusive")


def test_detection_returns_structured_gambling_indicators() -> None:
    result = detect_risk("Daftar slot online dengan odds dan deposit.")
    assert "online_gambling" in result.category_candidates
    assert "slot" in result.matched_indicators
    assert result.evidence_excerpts
    assert result.review_recommendation == "Needs human review"
