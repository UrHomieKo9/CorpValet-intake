"""
doc_generator.py
Builds a one-page Word (.docx) intake confirmation document for a
submission using python-docx. Runs entirely in-process — no external
converters needed at request time.
"""

from pathlib import Path

from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE_DIR = Path(__file__).resolve().parent
DOCS_DIR = BASE_DIR / "generated_docs"
DOCS_DIR.mkdir(exist_ok=True)

INK = RGBColor(0x1E, 0x2B, 0x23)
BRASS = RGBColor(0x96, 0x70, 0x3D)
MUTED = RGBColor(0x5B, 0x5B, 0x52)

FIELD_LABELS = [
    ("full_name", "Full Name"),
    ("email", "Email"),
    ("business_name", "Business Name"),
    ("entity_type", "Entity Type"),
    ("state_of_formation", "State of Formation"),
    ("registered_agent_required", "Registered Agent Required"),
]


def _shade_cell(cell, hex_color: str) -> None:
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), hex_color)
    cell._tc.get_or_add_tcPr().append(shd)


def generate_intake_document(submission_id: int, data: dict, submitted_at: str) -> Path:
    """Generate and save a Word confirmation doc, return its path."""
    doc = Document()

    section = doc.sections[0]
    section.left_margin = Inches(0.9)
    section.right_margin = Inches(0.9)
    section.top_margin = Inches(0.8)
    section.bottom_margin = Inches(0.8)

    # Letterhead
    brand = doc.add_paragraph()
    brand_run = brand.add_run("CORPVALET")
    brand_run.bold = True
    brand_run.font.size = Pt(20)
    brand_run.font.color.rgb = BRASS
    brand_run.font.name = "Georgia"

    tagline = doc.add_paragraph()
    tagline_run = tagline.add_run("Business Formation & Registered Agent Services")
    tagline_run.font.size = Pt(9)
    tagline_run.font.color.rgb = MUTED
    tagline.space_after = Pt(2)

    # Rule under letterhead
    rule_p = doc.add_paragraph()
    rule_p.paragraph_format.space_after = Pt(10)
    p_pr = rule_p._p.get_or_add_pPr()
    p_bdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "8")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "96703D")
    p_bdr.append(bottom)
    p_pr.append(p_bdr)

    # Title
    title = doc.add_paragraph()
    title_run = title.add_run("Client Intake Confirmation")
    title_run.bold = True
    title_run.font.size = Pt(15)
    title_run.font.color.rgb = INK

    meta = doc.add_paragraph()
    meta_run = meta.add_run(f"Reference #{submission_id:05d}   |   Received {submitted_at} UTC")
    meta_run.font.size = Pt(9.5)
    meta_run.font.color.rgb = MUTED
    meta.paragraph_format.space_after = Pt(14)

    # Details table
    table = doc.add_table(rows=0, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    widths = (Inches(2.1), Inches(3.6))

    for field_key, label in FIELD_LABELS:
        row_cells = table.add_row().cells
        row_cells[0].width, row_cells[1].width = widths

        label_p = row_cells[0].paragraphs[0]
        label_run = label_p.add_run(label)
        label_run.bold = True
        label_run.font.size = Pt(10.5)
        label_run.font.color.rgb = INK
        _shade_cell(row_cells[0], "F1EEE3")

        value_p = row_cells[1].paragraphs[0]
        value_run = value_p.add_run(str(data[field_key]))
        value_run.font.size = Pt(10.5)
        value_run.font.color.rgb = INK

    doc.add_paragraph().paragraph_format.space_after = Pt(6)

    note = doc.add_paragraph()
    note_run = note.add_run(
        "This document confirms receipt of the business formation intake "
        "information above. A member of the CorpValet team will follow up "
        "within 1-2 business days to continue the formation process."
    )
    note_run.font.size = Pt(9.5)
    note_run.font.color.rgb = MUTED
    note_run.italic = True

    footer = doc.add_paragraph()
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer_run = footer.add_run("CorpValet  ·  Generated automatically at time of submission")
    footer_run.font.size = Pt(8)
    footer_run.font.color.rgb = MUTED
    footer.paragraph_format.space_before = Pt(24)

    doc_path = DOCS_DIR / f"intake_{submission_id}.docx"
    doc.save(doc_path)
    return doc_path
