# chains/pdf_export.py

import os
import re
from datetime import datetime
from fpdf import FPDF


# ─────────────────────────────────────────────────────────────────
# Get ROOT output folder — always correct no matter where you run
# ─────────────────────────────────────────────────────────────────

def get_output_dir() -> str:
    """
    Always returns ROOT/output/ folder path.
    Works no matter which folder you run from.
    """
    ROOT_DIR   = os.path.dirname(
                     os.path.dirname(
                         os.path.abspath(__file__)
                     )
                 )
    OUTPUT_DIR = os.path.join(ROOT_DIR, "output")
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    return OUTPUT_DIR


# ─────────────────────────────────────────────────────────────────
# Custom PDF Class
# ─────────────────────────────────────────────────────────────────

class ReportPDF(FPDF):

    def __init__(self, company: str, ticker: str):
        super().__init__()
        self.company = company
        self.ticker  = ticker
        self.set_margins(15, 20, 15)
        self.set_auto_page_break(auto=True, margin=20)

    def header(self):
        """Runs automatically at top of every page."""
        self.set_fill_color(15, 30, 60)
        self.rect(0, 0, 210, 14, "F")
        self.set_font("Helvetica", "B", 9)
        self.set_text_color(255, 255, 255)
        self.set_xy(10, 3)
        self.cell(
            0, 8,
            f"AI FINANCIAL RESEARCH  |  "
            f"{self.company.upper()} ({self.ticker.upper()})",
            ln=False
        )
        self.set_xy(0, 3)
        self.cell(
            190, 8,
            f"CONFIDENTIAL  |  {datetime.now().strftime('%d %b %Y')}",
            align="R"
        )
        self.set_text_color(0, 0, 0)
        self.ln(10)

    def footer(self):
        """Runs automatically at bottom of every page."""
        self.set_y(-12)
        self.set_font("Helvetica", "I", 7)
        self.set_text_color(140, 140, 140)
        self.cell(
            0, 10,
            f"AI-generated for educational purposes only. "
            f"Not financial advice.  |  "
            f"Page {self.page_no()}/{{nb}}",
            align="C",
        )


# ─────────────────────────────────────────────────────────────────
# Main Export Function
# ─────────────────────────────────────────────────────────────────

def export_to_pdf(
    report_markdown: str,
    company:         str,
    ticker:          str,
    output_dir:      str = None,
) -> str:
    """
    Converts markdown report into a PDF file.
    Always saves to ROOT/output/ folder.

    Input:
      report_markdown → full report text
      company         → e.g. 'Apple Inc'
      ticker          → e.g. 'AAPL'
      output_dir      → ignored, always uses ROOT/output/

    Output:
      filepath → path to saved PDF
    """

    # ── ALWAYS use ROOT/output/ ───────────────
    # ignore output_dir parameter completely
    # calculate from __file__ location instead
    output_dir = get_output_dir()
    print(f"   📁 Saving PDF to: {output_dir}")

    # ── Create PDF ────────────────────────────
    pdf = ReportPDF(company=company, ticker=ticker)
    pdf.alias_nb_pages()
    pdf.add_page()

    # ── Process each line ─────────────────────
    lines = report_markdown.split("\n")

    for line in lines:
        line = line.strip()

        # ── Skip empty lines ──────────────────
        if not line or line.isspace():
            pdf.ln(2)
            continue

        # ── H1 heading (# Title) ──────────────
        if line.startswith("# "):
            text = _clean_text(line[2:].strip())
            pdf.set_font("Helvetica", "B", 16)
            pdf.set_text_color(15, 30, 60)
            pdf.set_fill_color(235, 240, 250)
            pdf.multi_cell(180, 10, text, fill=True)
            pdf.ln(2)
            pdf.set_text_color(0, 0, 0)

        # ── H2 heading (## Title) ─────────────
        elif line.startswith("## "):
            text = _clean_text(line[3:].strip())
            pdf.ln(4)
            pdf.set_font("Helvetica", "B", 12)
            pdf.set_text_color(20, 60, 120)
            pdf.set_draw_color(20, 60, 120)
            pdf.multi_cell(180, 8, text, border="B")
            pdf.set_text_color(0, 0, 0)
            pdf.set_draw_color(0, 0, 0)
            pdf.ln(2)

        # ── H3 heading (### Title) ────────────
        elif line.startswith("### "):
            text = _clean_text(line[4:].strip())
            pdf.set_font("Helvetica", "B", 10)
            pdf.set_text_color(50, 50, 50)
            pdf.multi_cell(180, 7, text)
            pdf.set_text_color(0, 0, 0)

        # ── Horizontal line ───────────────────
        elif line.startswith("---") or line.startswith("───"):
            pdf.set_draw_color(200, 200, 200)
            pdf.line(15, pdf.get_y(), 195, pdf.get_y())
            pdf.ln(3)
            pdf.set_draw_color(0, 0, 0)

        # ── Bullet point (- item) ─────────────
        elif line.startswith("- ") or line.startswith("* "):
            text = _clean_text(_remove_bold_markers(line[2:]))
            pdf.set_font("Helvetica", size=9)
            pdf.set_x(18)
            pdf.cell(5, 5, "-", ln=False)
            pdf.multi_cell(172, 5, text)

        # ── Numbered list (1. item) ───────────
        elif re.match(r"^\d+\.\s", line):
            text = _clean_text(_remove_bold_markers(line))
            pdf.set_font("Helvetica", size=9)
            pdf.set_x(18)
            pdf.multi_cell(172, 5, text)

        # ── Normal paragraph text ─────────────
        else:
            text = _clean_text(_remove_bold_markers(line))
            if text.strip():
                pdf.set_font("Helvetica", size=9)
                pdf.multi_cell(180, 5, text)

    # ── Build filename and save ───────────────
    timestamp = datetime.now().strftime("%Y%m%d_%H%M")
    filename  = f"{ticker.upper()}_report_{timestamp}.pdf"
    filepath  = os.path.join(output_dir, filename)
    pdf.output(filepath)

    return filepath


# ─────────────────────────────────────────────────────────────────
# Helper Functions
# ─────────────────────────────────────────────────────────────────

def _remove_bold_markers(text: str) -> str:
    """Removes **bold** markdown markers."""
    return re.sub(r"\*\*(.*?)\*\*", r"\1", text)


def _clean_text(text: str) -> str:
    """
    Cleans text for PDF rendering.
    Removes emojis and special unicode
    that fpdf2 cannot render.
    """
    clean = re.sub(
        r"[^\x00-\x7F\u00C0-\u024F]+",
        "",
        text
    )
    clean = re.sub(r"\s+", " ", clean).strip()
    return clean