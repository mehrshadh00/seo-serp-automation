# Architecture

## Data flow

1. The CLI loads configuration from the local environment and reads the first column of the first XLSX worksheet.
2. Keyword normalization removes blank rows and duplicates while preserving the original display text.
3. The provider interface sends one Google search request per keyword through Serper.dev with gl=ir and hl=fa.
4. Only the provider's organic result array is passed to the output mapper. The first five entries are mapped to title, link, snippet, and optional date.
5. Successful responses are appended to a UTF-8 JSONL checkpoint and flushed immediately.
6. The final XLSX contains a SEO Research sheet and, when needed, a Search Errors sheet.

## Resume behavior

The checkpoint is stored beside the output workbook. A later run using the same output path skips keywords already recorded with status=success. Failed keywords are not checkpointed, so they can be retried on the next run. Use --no-resume to discard the old checkpoint and start over.

## Cost and safety boundaries

- The API key is read from SERPER_API_KEY and must stay in the local .env file.
- The application never purchases credits or configures billing.
- One retry is configured by default. For a 1,000-keyword batch, this bounds one uninterrupted run to at most 2,000 HTTP attempts; the provider's free allowance and terms must still be checked in the account dashboard.
- No target website is crawled. Snippets and dates are whatever the search provider returns.

## Provider replacement

The SearchProvider abstract class is the seam for replacing Serper with another search backend. Excel reading, result mapping, checkpointing, and workbook export do not depend on Serper-specific HTTP code.
