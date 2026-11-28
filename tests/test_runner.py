from pathlib import Path

from seo_serp_automation.runner import run_batch


class CountingProvider:
    def __init__(self):
        self.calls = []

    def search(self, keyword):
        self.calls.append(keyword)
        return [{"title": f"نتیجه {keyword}", "link": "https://example.com", "snippet": "توضیح"}]


def test_resume_skips_keywords_already_checkpointed(tmp_path: Path):
    provider = CountingProvider()
    output = tmp_path / "results.xlsx"
    checkpoint = tmp_path / "results.checkpoint.jsonl"

    run_batch(["هوش مصنوعی", "یادگیری ماشین"], provider, output, checkpoint, delay_seconds=0)
    assert provider.calls == ["هوش مصنوعی", "یادگیری ماشین"]
    assert output.exists()

    second_output = tmp_path / "resumed.xlsx"
    run_batch(["هوش مصنوعی", "یادگیری ماشین"], provider, second_output, checkpoint, delay_seconds=0)
    assert provider.calls == ["هوش مصنوعی", "یادگیری ماشین"]
    assert second_output.exists()


def test_failed_keyword_is_not_checkpointed_and_can_be_retried(tmp_path: Path):
    class SometimesFailingProvider:
        def __init__(self):
            self.calls = 0
        def search(self, keyword):
            self.calls += 1
            if self.calls == 1:
                raise RuntimeError("temporary failure")
            return [{"title": "Recovered", "link": "https://example.com"}]

    provider = SometimesFailingProvider()
    checkpoint = tmp_path / "resume.jsonl"
    run_batch(["کلیدواژه"], provider, tmp_path / "first.xlsx", checkpoint, delay_seconds=0)
    run_batch(["کلیدواژه"], provider, tmp_path / "second.xlsx", checkpoint, delay_seconds=0)
    assert provider.calls == 2
