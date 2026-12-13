# Smart Excel Cleaner

A local Flask app for reviewing and cleaning flat tables before exporting a two-sheet Excel workbook. Uses pandas for duplicate detection and openpyxl for Excel I/O. All demo records are fictional.

![Original orders](portfolio/before.png)
![Cleaned orders](portfolio/after.png)

## Run

Use Python 3.11–3.13. On macOS, double-click Start.command or run `bash Start.command` in the project directory. It opens a browser on a free loopback port. First setup may need internet access to install packages. Stop with Control-C in Terminal.

For manual setup on macOS or Linux:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python launch.py
```

Choose **Try sample orders** or drop orders.xlsx onto the page. Compare Before and After, then download the workbook. The Report tab lists counts, duplicate record positions and blank counts by column. See portfolio/cleaned.xlsx for an example. Run python showcase.py to refresh the SVG views and sample export.

## Rules and limits

- Trusted local data only. No external API or database. Keep the original file. This is a local development app, not a hosted multi-user service.
- UTF-8 comma-separated CSV or first worksheet of XLSX with a single unique header row. Blank CSV lines are skipped. Maximum 5 MB upload, 25 MB expanded workbook, 10,000 data rows, 100 columns and 250,000 cells. Preview shows up to 100 rows and six columns with long values abbreviated.
- Removes outer whitespace and keeps the first occurrence of each matching full row after normalization. Date columns need the word Date separated by spaces, underscores or hyphens. Supports year-first dates, English abbreviated months and slash or dash numeric dates. Choose day/month order for ambiguous entries. Normalized dates export as ISO text. Empty values are never guessed.
- Outputs a new values-only workbook. Formatting, extra sheets, charts, and Excel display masks are not copied. Use text for identifiers with leading zeros. Formula and error cells in XLSX must be converted to values first. CSV values remain text.
- Counts for dates and spacing refer to the input before deduplication. Blank counts refer to retained rows.
