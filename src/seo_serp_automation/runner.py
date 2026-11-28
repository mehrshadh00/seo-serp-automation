"""Batch orchestration, checkpointing and resumable execution."""
import json
import logging
import time
from pathlib import Path
from typing import Any
from .excel_io import build_result_row, export_workbook
from .provider import SearchProvider

LOGGER = logging.getLogger(__name__)

def _load_checkpoint(path: Path) -> dict[str, dict[str, Any]]:
    completed: dict[str, dict[str, Any]] = {}
    if not path.exists():
        return completed
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            try:
                item = json.loads(line)
                if item.get("status") == "success":
                    completed[item["keyword"]] = item
            except (json.JSONDecodeError, KeyError, TypeError):
                LOGGER.warning("Ignoring malformed checkpoint line.")
    return completed

def run_batch(keywords: list[str], provider: SearchProvider, output_path: str | Path, checkpoint_path: str | Path, delay_seconds: float = 1.0, resume: bool = True, limit: int = 5) -> Path:
    """Search keywords, persist each success, and export an XLSX workbook."""
    checkpoint = Path(checkpoint_path)
    checkpoint.parent.mkdir(parents=True, exist_ok=True)
    completed = _load_checkpoint(checkpoint) if resume else {}
    if not resume and checkpoint.exists():
        checkpoint.unlink()
    rows: list[dict[str, str]] = []
    errors: list[dict[str, str]] = []
    total = len(keywords)
    with checkpoint.open("a", encoding="utf-8") as handle:
        for index, keyword in enumerate(keywords, start=1):
            if keyword in completed:
                LOGGER.info("[%s/%s] Skipping completed keyword: %s", index, total, keyword)
                rows.append(build_result_row(keyword, completed[keyword].get("organic", []), limit))
                continue
            LOGGER.info("[%s/%s] Searching: %s", index, total, keyword)
            try:
                organic = provider.search(keyword)[:limit]
                item = {"keyword": keyword, "status": "success", "organic": organic}
                handle.write(json.dumps(item, ensure_ascii=False) + "\n")
                handle.flush()
                completed[keyword] = item
                rows.append(build_result_row(keyword, organic, limit))
                LOGGER.info("Received %s organic results.", len(organic))
            except Exception as exc:
                message = f"{type(exc).__name__}: {exc}"
                LOGGER.exception("Search failed for keyword %r", keyword)
                errors.append({"Keyword": keyword, "Error": message})
                rows.append(build_result_row(keyword, [], limit))
            if index < total and delay_seconds > 0:
                time.sleep(delay_seconds)
    return export_workbook(rows, errors, output_path)
