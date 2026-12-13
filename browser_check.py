"""Run an end-to-end demo and capture the browser views using synthetic data."""
from pathlib import Path
from threading import Thread

from openpyxl import load_workbook
from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server

from app import app


def check():
    Path('screenshots').mkdir(exist_ok=True)
    with make_server('127.0.0.1', 0, app) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={'width': 1360, 'height': 940})
        page.goto(f'http://127.0.0.1:{server.server_port}/')
        page.locator('#sample').click()
        page.locator('#chart svg').wait_for()
        for mode in ('before', 'after'):
            page.locator('#' + mode).click()
            page.screenshot(path=f'screenshots/{mode}.png', full_page=True)
        with page.expect_download() as downloaded:
            page.locator('#save').click()
        with open(downloaded.value.path(), 'rb') as stream:
            workbook = load_workbook(stream)
        assert workbook['Clean data'].max_row == 121
        assert dict(workbook['Report'].values)['retained'] == 120
        browser.close()
        server.shutdown()


if __name__ == '__main__':
    check()
