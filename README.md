# SEO SERP Automation

A resumable Python tool for Persian Google search research. It reads an Excel workbook containing one keyword column, retrieves the first five organic results through Serper.dev, and exports a formatted Excel workbook.

## Features

- Persian keyword support through native XLSX input/output.
- Google Iran localization: gl=ir, hl=fa.
- Five organic results per keyword: title, URL, Google snippet, and date when supplied.
- Uses Serper's dedicated organic response array; ad blocks are not exported as organic results.
- Checkpoints each successful keyword and resumes completed work after interruption.
- Retries transient timeouts, connection errors, rate limits, and server errors with exponential backoff.
- Writes failed keywords to a separate Search Errors worksheet.
- Keeps API credentials in .env, never in source code.
- Unit tests and GitHub Actions CI.

## Requirements

- Python 3.11+
- A Serper.dev API key: https://serper.dev/
- Internet access to https://google.serper.dev/search

> Free-tier note: Serper has advertised a one-time allowance of 2,500 queries for new accounts. Confirm the current quota and terms in your account dashboard before company use. This application does not purchase credits or enable billing. Each keyword normally makes one request; retries can consume additional queries.

## Setup (Windows PowerShell)

    git clone https://github.com/mehrshadh00/seo-serp-automation.git
    cd seo-serp-automation
    git checkout feat/initial-implementation

    py -3.11 -m venv .venv
    .\.venv\Scripts\Activate.ps1

    python -m pip install --upgrade pip
    pip install -r requirements-dev.txt

    Copy-Item .env.example .env
    notepad .env

Add your key to .env:

    SERPER_API_KEY=your_real_api_key

Never commit or share .env.

## Prepare the input workbook

Create input/keywords.xlsx. Put keywords in the first column of the first worksheet. The column heading can be Persian or English. Blank rows and duplicates (case/whitespace normalized) are ignored.

Example:

| کلیدواژه |
|---|
| هوش مصنوعی |
| بهترین ابزارهای هوش مصنوعی |
| یادگیری ماشین |

## Run

    python main.py

Optional arguments:

    python main.py --input input/keywords.xlsx --output output/research.xlsx
    python main.py --delay 1.5
    python main.py --no-resume
    python main.py --verbose

- Default output: output/seo_research_TIMESTAMP.xlsx
- A matching .checkpoint.jsonl file is created beside the output.
- Run again with the same output path to resume successful keywords.
- Use --no-resume to discard the old checkpoint and start again.
- Default delay is one second between keywords. Respect the provider's current rate limits.

## Output format

The SEO Research worksheet has these columns:

Keyword, then for each of Website 1 through Website 5: Title, URL, Snippet, and Date.

The workbook is right-to-left, has frozen headers, filters, wrapped cells, and clickable URL cells. If a date or snippet is not supplied, the cell stays blank. Dates are kept as displayed by Google/Serper (for example, 2 days ago), not converted into guessed calendar dates.

The Search Errors worksheet is added only when one or more keywords fail.

## Tests

    pip install -r requirements-dev.txt
    pytest

## Important limitations

- Search results vary by time, location, device, and Google's ranking systems. gl=ir and hl=fa request Iran/Persian localization but do not guarantee every result is Iranian or Persian.
- The snippet is the search-result description, not necessarily the page's actual meta description.
- Publication dates are optional and may be absent.
- The application collects the first five entries returned in Serper's organic array. It does not crawl each target website.
- The free quota is controlled by Serper, not this repository. Check the provider dashboard and terms; this project has no automatic paid fallback.

## Project layout

    .
    ├── .github/workflows/tests.yml
    ├── input/
    ├── output/
    ├── src/seo_serp_automation/
    │   ├── config.py
    │   ├── excel_io.py
    │   ├── provider.py
    │   ├── runner.py
    │   └── cli.py
    ├── tests/
    ├── .env.example
    ├── main.py
    ├── pyproject.toml
    └── requirements.txt

## License

No license has been selected. All rights reserved by default unless the repository owner adds a license.
