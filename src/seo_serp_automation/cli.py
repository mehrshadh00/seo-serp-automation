"""Command-line interface."""
import argparse
import logging
from datetime import datetime
from pathlib import Path
from .config import Settings
from .excel_io import load_keywords
from .provider import SerperProvider
from .runner import run_batch

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Research the first five Persian Google organic results for Excel keywords.")
    parser.add_argument("--input", default="input/keywords.xlsx", help="Input .xlsx file")
    parser.add_argument("--output", default=None, help="Output .xlsx path")
    parser.add_argument("--delay", type=float, default=1.0, help="Seconds between keyword searches")
    parser.add_argument("--no-resume", action="store_true", help="Ignore and reset the previous checkpoint")
    parser.add_argument("--limit", type=int, default=5, help="This version supports exactly five result slots")
    parser.add_argument("--verbose", action="store_true", help="Enable debug logging")
    return parser

def main() -> None:
    args = build_parser().parse_args()
    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
    if args.limit != 5:
        raise SystemExit("This version exports exactly five result slots; --limit must be 5.")
    if args.delay < 0:
        raise SystemExit("--delay cannot be negative.")
    try:
        settings = Settings.from_env()
        keywords = load_keywords(args.input)
    except (ValueError, FileNotFoundError) as exc:
        raise SystemExit(str(exc)) from exc
    if not keywords:
        raise SystemExit("No non-empty keywords were found in the first Excel column.")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = Path(args.output or f"output/seo_research_{timestamp}.xlsx")
    checkpoint_path = output_path.with_suffix(".checkpoint.jsonl")
    provider = SerperProvider(api_key=settings.api_key, endpoint=settings.endpoint, country=settings.country, language=settings.language, num_results=settings.results_per_search, timeout=settings.timeout_seconds, max_retries=settings.max_retries, backoff_seconds=settings.retry_backoff_seconds)
    logging.info("Loaded %s unique keywords.", len(keywords))
    logging.info("Search locale: Google Iran (gl=%s, hl=%s).", settings.country, settings.language)
    logging.info("Checkpoint: %s", checkpoint_path)
    result = run_batch(keywords=keywords, provider=provider, output_path=output_path, checkpoint_path=checkpoint_path, delay_seconds=args.delay, resume=not args.no_resume)
    logging.info("Finished. Excel workbook saved to: %s", result)

if __name__ == "__main__":
    main()
