import re
from pathlib import Path

import markdown
from weasyprint import HTML, CSS
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH


def markdown_to_html(md_content: str) -> str:
    """Convert markdown to HTML."""
    return markdown.markdown(md_content, extensions=["tables", "fenced_code"])


def save_markdown(md_content: str, output_path: str) -> None:
    """Save markdown content to file."""
    Path(output_path).write_text(md_content, encoding="utf-8")


def save_pdf(md_content: str, output_path: str, css_path: str) -> None:
    """Convert markdown to PDF via HTML + CSS."""
    html_content = markdown_to_html(md_content)
    full_html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"></head>
<body>{html_content}</body></html>"""

    stylesheets = []
    if Path(css_path).exists():
        stylesheets.append(CSS(filename=css_path))

    HTML(string=full_html).write_pdf(output_path, stylesheets=stylesheets)


def save_docx(md_content: str, output_path: str) -> None:
    """Convert markdown to Word document."""
    doc = Document()

    for line in md_content.split("\n"):
        stripped = line.strip()
        if not stripped:
            continue

        if stripped.startswith("# "):
            p = doc.add_heading(stripped[2:], level=1)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif stripped.startswith("## "):
            doc.add_heading(stripped[3:], level=2)
        elif stripped.startswith("### "):
            doc.add_heading(stripped[4:], level=3)
        elif stripped.startswith("- ") or stripped.startswith("* "):
            text = stripped[2:]
            p = doc.add_paragraph(style="List Bullet")
            _add_formatted_text(p, text)
        elif stripped == "---":
            continue
        else:
            p = doc.add_paragraph()
            _add_formatted_text(p, stripped)

    doc.save(output_path)


def _add_formatted_text(paragraph, text: str) -> None:
    """Add text with bold (**text**) formatting to a paragraph."""
    parts = re.split(r"(\*\*[^*]+\*\*)", text)
    for part in parts:
        if part.startswith("**") and part.endswith("**"):
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        else:
            paragraph.add_run(part)
