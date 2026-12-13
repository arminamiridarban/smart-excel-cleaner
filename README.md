# Smart Excel Cleaner

[![Tests](https://github.com/arminamiridarban/smart-excel-cleaner/actions/workflows/tests.yml/badge.svg)](https://github.com/arminamiridarban/smart-excel-cleaner/actions/workflows/tests.yml)

Clean an Excel or CSV export on your computer. Compare the original rows with the cleaned data, then download a new workbook with a separate quality report. The original file stays untouched.

## Try the order cleanup

Launch the app and choose **Try sample orders**. This demo uses fictional orders with inconsistent dates, repeated records and missing cities.

| Result | Count |
| --- | ---: |
| Input orders | 128 |
| Duplicate rows removed | 8 |
| Orders retained | 120 |
| Cells trimmed before deduplication | 32 |
| Dates standardized before deduplication | 88 |
| Missing cells left for review | 7 |

[Sample CSV](static/orders.csv) · [Sample Excel file](orders.xlsx) · [Cleaned workbook and report](portfolio/cleaned.xlsx)

![Original orders with duplicate rows highlighted](portfolio/before.png)
![Cleaned orders with missing cities flagged](portfolio/after.png)

## Run locally

Use Python 3.11–3.13. On macOS, run `bash Start.command` in the project directory. This opens a local browser tab. First setup may need internet access to install packages. Stop with Control-C in Terminal.

For manual setup on macOS or Linux:

~~~sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python launch.py
~~~

Choose **Try sample orders** or drop orders.xlsx onto the page. Compare Before and After, then download the workbook. The Report tab lists counts, duplicate record positions and blank counts by column.

## Rules and limits

- Use trusted local files. The app runs on the loopback interface and uses no external data service. Keep the original file.
- Upload a UTF-8 comma-separated CSV or an XLSX workbook with unique headers. Only the first sheet is read. Blank CSV lines are skipped.
- Limits are 5 MB per upload, 25 MB per expanded workbook, 10,000 data rows, 100 columns and 250,000 cells. Previews show the first 100 rows and six columns. Export includes all retained rows and columns.
- Trimming removes outer whitespace. Duplicate detection keeps the first matching full row after normalization.
- Date columns need the word Date separated by spaces, underscores or hyphens. Supports year-first dates, English abbreviated months and slash or dash numeric dates. Choose day or month first to resolve ambiguous dates. Normalized dates export as ISO text. Empty values stay blank.
- The new workbook contains values only. Formatting, extra sheets, charts and display masks are not copied. Use text for identifiers with leading zeros. Convert formulas and errors to values before importing. CSV values stay text.

## Development and testing

Flask handles uploads, pandas detects duplicates and openpyxl creates the workbook. The browser interface uses plain JavaScript.

~~~sh
python -m unittest -v
# Optional browser test
python -m pip install playwright
python -m playwright install chromium
python browser_check.py
~~~

The browser test loads the sample, captures both views and checks the downloaded Excel file. [GitHub Actions](https://github.com/arminamiridarban/smart-excel-cleaner/actions/workflows/tests.yml) runs the tests on pushes and pull requests. Open a successful run and download **app-screenshots** under Artifacts for the full browser views.
