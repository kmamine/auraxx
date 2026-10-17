"""Generates the real, downloadable PDF for /example-report by actually
printing the live rendered page through Chromium (via Playwright), not a
separately hand-built document -- the PDF and the web page are always
the same content.

Uses Playwright specifically (over the simpler gstack browse.exe `pdf`
command used earlier) because it exposes Chrome's real native
header/footer template feature (Page.printToPDF's displayHeaderFooter +
headerTemplate/footerTemplate, including the special `pageNumber`/
`totalPages` classes Chrome fills in itself). That's the only real way
to get actual page numbers: CSS `@page` margin-box counters
(`@bottom-center { content: counter(page) }`) are part of the CSS Paged
Media spec but Chrome has never implemented them, a well-documented
Chromium gap, so there's no CSS-only path to real page numbers here.

Requires: pip install playwright && python -m playwright install chromium

Usage: python scripts/generate_example_report_pdf.py [url] [out.pdf]
  Defaults to http://localhost:3000/example-report (dev server must be
  running) and apps/web/public/example-report.pdf.
"""

from __future__ import annotations

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

REPO_ROOT = Path(__file__).resolve().parent.parent

HEADER_TEMPLATE = """
<div style="width:100%; font-family:'IBM Plex Mono',monospace; font-size:8px;
            color:#6B6560; padding:0 0.75in; display:flex; justify-content:space-between;
            border-bottom:1px solid #DEDAD3; padding-bottom:6px; margin-top:0.25in;">
  <span>AURAXX &middot; EXAMPLE REPORT</span>
  <span>Illustrative example, not a real client's report</span>
</div>
"""

FOOTER_TEMPLATE = """
<div style="width:100%; font-family:'IBM Plex Mono',monospace; font-size:8px;
            color:#6B6560; padding:0 0.75in; display:flex; justify-content:space-between;
            border-top:1px solid #DEDAD3; padding-top:6px; margin-bottom:0.2in;">
  <span>Auraxx is a portfolio project, not a commercial product.</span>
  <span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span>
</div>
"""


def main() -> None:
    url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:3000/example-report"
    out_path = Path(sys.argv[2]) if len(sys.argv) > 2 else REPO_ROOT / "apps/web/public/example-report.pdf"

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(url, wait_until="networkidle")
        page.pdf(
            path=str(out_path),
            format="Letter",
            print_background=True,
            display_header_footer=True,
            header_template=HEADER_TEMPLATE,
            footer_template=FOOTER_TEMPLATE,
            margin={"top": "0.95in", "bottom": "0.9in", "left": "0.75in", "right": "0.75in"},
        )
        browser.close()

    print(f"Wrote {out_path} ({out_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
