from app.agent import run_chat, SESSIONS


def setup_function():
    SESSIONS.clear()


def test_asks_for_country_when_country_specific_question_is_ambiguous():
    result = run_chat("Какая стипендия?", "s1")
    assert result["need_clarification"] is True
    assert "Германия" in result["answer"]
    assert "Франция" in result["answer"]


def test_uses_session_country_context():
    run_chat("Германия", "s2")
    result = run_chat("Какой налог?", "s2")
    assert result["need_clarification"] is False
    assert "15%" in result["answer"]
    assert result["sources"][0]["file"] == "germany_rules.txt"


def test_can_compare_two_countries():
    result = run_chat("Сравни стипендию Германии и Франции", "s3")
    assert "1200 евро" in result["answer"]
    assert "1300 евро" in result["answer"]
