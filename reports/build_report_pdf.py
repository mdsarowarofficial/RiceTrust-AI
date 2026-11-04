"""Converts reports/FINAL_REPORT.md to FINAL_REPORT.pdf (markdown -> HTML -> headless Chrome/Edge print)."""
import subprocess
import sys
from pathlib import Path

import markdown

HERE = Path(__file__).resolve().parent
SRC = HERE / "FINAL_REPORT.md"
HTML = HERE / "FINAL_REPORT.html"
PDF = HERE / "FINAL_REPORT.pdf"
BROWSERS = [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"]

CSS = """
@page { size: A4; margin: 18mm 16mm; }
body { font-family: 'Segoe UI', Arial, sans-serif; font-size: 10.5pt; line-height: 1.5; color: #1a1a1a; }
h1 { font-size: 20pt; color: #14532d; border-bottom: 3px solid #34d399; padding-bottom: 6px; }
h2 { font-size: 15pt; color: #14532d; margin-top: 22px; border-bottom: 1px solid #cfe8d8; padding-bottom: 3px; page-break-after: avoid; }
h3 { font-size: 12pt; color: #1f6b3d; page-break-after: avoid; }
table { border-collapse: collapse; width: 100%; margin: 10px 0; font-size: 9.5pt; }
tr { page-break-inside: avoid; }
th { background: #e6f4ec; text-align: left; }
th, td { border: 1px solid #b9d6c4; padding: 4px 7px; }
code { background: #f1f5f2; padding: 1px 4px; border-radius: 3px; font-size: 9.5pt; }
blockquote { border-left: 4px solid #34d399; margin: 10px 0; padding: 4px 12px; background: #f4faf6; color: #333; }
img { max-width: 100%; border: 1px solid #ccc; border-radius: 4px; page-break-inside: avoid; }
p em { color: #444; }
hr { border: 0; border-top: 1px solid #ddd; }
"""


def main():
    body = markdown.markdown(SRC.read_text(encoding="utf-8"), extensions=["tables", "fenced_code", "sane_lists"])
    HTML.write_text(f"<!doctype html><html><head><meta charset='utf-8'><title>RiceTrust AI - Final Report</title>"
                    f"<style>{CSS}</style></head><body>{body}</body></html>", encoding="utf-8")
    exe = next((b for b in BROWSERS if Path(b).exists()), None)
    if not exe:
        sys.exit("No Chrome/Edge found. Open FINAL_REPORT.html in a browser and print to PDF.")
    subprocess.run([exe, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--print-to-pdf={PDF}", HTML.as_uri()],
                   check=True, timeout=120)
    print("wrote", PDF, PDF.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
