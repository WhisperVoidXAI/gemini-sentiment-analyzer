import pytest

from sentiment_analyzer import create_app
from sentiment_analyzer.analyzer import AnalyzerError, Sentiment, SentimentResult, parse_result
from sentiment_analyzer.config import Settings


class FakeAnalyzer:
    def __init__(self, result=None, error=None):
        self.result = result or SentimentResult(
            sentiment=Sentiment.POSITIVE, confidence=0.9, explanation="ok"
        )
        self.error = error
        self.calls = []

    def analyze(self, text):
        self.calls.append(text)
        if self.error:
            raise self.error
        return self.result


@pytest.fixture
def settings():
    return Settings(gemini_api_key=None, max_text_length=50)


def client_for(settings, analyzer):
    return create_app(settings=settings, analyzer=analyzer).test_client()


def test_index_page(settings):
    res = client_for(settings, FakeAnalyzer()).get("/")
    assert res.status_code == 200
    assert "محلل المشاعر" in res.get_data(as_text=True)


def test_health_reports_analyzer_state(settings):
    assert client_for(settings, FakeAnalyzer()).get("/health").json["analyzer_ready"] is True
    assert client_for(settings, None).get("/health").json["analyzer_ready"] is False


def test_analyze_success_strips_text(settings):
    fake = FakeAnalyzer()
    res = client_for(settings, fake).post("/api/analyze", json={"text": "  رائع  "})
    assert res.status_code == 200
    assert res.json == {"sentiment": "positive", "confidence": 0.9, "explanation": "ok"}
    assert fake.calls == ["رائع"]


@pytest.mark.parametrize("body", [{"text": ""}, {"text": "   "}, {"text": 5}, {}, ["x"]])
def test_analyze_rejects_bad_input(settings, body):
    assert client_for(settings, FakeAnalyzer()).post("/api/analyze", json=body).status_code == 400


def test_analyze_rejects_non_json(settings):
    res = client_for(settings, FakeAnalyzer()).post("/api/analyze", data="hi")
    assert res.status_code == 400


def test_analyze_text_too_long(settings):
    res = client_for(settings, FakeAnalyzer()).post("/api/analyze", json={"text": "a" * 51})
    assert res.status_code == 413


def test_analyze_without_api_key_returns_503(settings):
    assert client_for(settings, None).post("/api/analyze", json={"text": "hi"}).status_code == 503


def test_analyzer_error_returns_502(settings):
    fake = FakeAnalyzer(error=AnalyzerError("down"))
    res = client_for(settings, fake).post("/api/analyze", json={"text": "hi"})
    assert res.status_code == 502
    assert res.json["error"] == "down"


def test_parse_result_valid():
    r = parse_result('{"sentiment": "negative", "confidence": 0.7, "explanation": "bad"}')
    assert r.sentiment is Sentiment.NEGATIVE


@pytest.mark.parametrize(
    "raw",
    [
        None,
        "",
        "not json",
        '{"sentiment": "angry", "confidence": 0.5}',
        '{"sentiment": "positive", "confidence": 2}',
    ],
)
def test_parse_result_invalid(raw):
    with pytest.raises(AnalyzerError):
        parse_result(raw)
