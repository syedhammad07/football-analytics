"""Render magazine/issue.html to output/The_Quiet_Captain_Gundogan.pdf with WeasyPrint.

    python analysis/seasons.py && python analysis/charts.py && python magazine/build.py
"""
from pathlib import Path

from weasyprint import HTML

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "output" / "The_Quiet_Captain_Gundogan.pdf"

HTML(filename=str(HERE / "issue.html"), base_url=str(HERE)).write_pdf(str(OUT))
print("saved", OUT)
