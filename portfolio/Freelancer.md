# Smart Excel Cleaner | Python automation

I built a local web app for people who repeatedly clean order exports before reporting. Drop in a CSV or Excel file, compare the original and cleaned rows, then download a new workbook with a separate report.

In a demo with 128 fictional orders, the app trimmed spaces in 32 cells, standardized 88 dates and removed 8 duplicate rows. It flagged 7 missing values in the remaining 120 orders so a person could review them. Ambiguous dates stay unchanged unless the user chooses the date order.

I built the cleaning logic, browser interface, Excel export and automated tests using Python, Flask, pandas, openpyxl and JavaScript.
