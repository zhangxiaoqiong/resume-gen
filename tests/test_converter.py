from pathlib import Path

from resume_gen.converter import markdown_to_html, save_markdown, save_pdf, save_docx


def test_markdown_to_html():
    md = "# 标题\n\n**加粗**文本"
    html = markdown_to_html(md)
    assert "<h1>" in html
    assert "<strong>" in html


def test_save_markdown(tmp_path):
    out = tmp_path / "test.md"
    save_markdown("# 简历内容", str(out))
    assert out.read_text() == "# 简历内容"


def test_save_pdf(tmp_path):
    out = tmp_path / "test.pdf"
    css_path = Path(__file__).parent.parent / "templates" / "resume.css"
    save_pdf("# 测试简历\n\n- 技能1\n- 技能2", str(out), str(css_path))
    assert out.exists()
    assert out.stat().st_size > 0


def test_save_docx(tmp_path):
    out = tmp_path / "test.docx"
    save_docx("# 测试简历\n\n## 工作经历\n\n- 经历1\n- 经历2\n\n普通段落", str(out))
    assert out.exists()
    assert out.stat().st_size > 0
