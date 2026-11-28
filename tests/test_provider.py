import pytest
from seo_serp_automation.provider import SearchProviderError, SerperProvider

class FakeResponse:
    status_code = 200
    def raise_for_status(self):
        return None
    def json(self):
        return {"organic": [{"title": "نتیجه", "link": "https://example.com", "snippet": "توضیح"}], "ads": [{"title": "آگهی"}]}

class FakeSession:
    def __init__(self):
        self.headers = {}
        self.calls = []
    def post(self, url, json, timeout):
        self.calls.append((url, json, timeout))
        return FakeResponse()

def test_serper_sends_iran_persian_parameters_and_returns_organic_only():
    session = FakeSession()
    provider = SerperProvider(api_key="test-key", session=session)
    results = provider.search("هوش مصنوعی")
    assert session.headers["X-API-KEY"] == "test-key"
    assert session.calls[0][1] == {"q": "هوش مصنوعی", "gl": "ir", "hl": "fa", "num": 10}
    assert len(results) == 1
    assert results[0]["title"] == "نتیجه"

def test_serper_rejects_invalid_organic_payload():
    class InvalidResponse(FakeResponse):
        def json(self):
            return {"organic": "not-a-list"}
    class InvalidSession(FakeSession):
        def post(self, url, json, timeout):
            return InvalidResponse()
    provider = SerperProvider(api_key="test-key", session=InvalidSession())
    with pytest.raises(SearchProviderError, match="organic"):
        provider.search("کلیدواژه")
