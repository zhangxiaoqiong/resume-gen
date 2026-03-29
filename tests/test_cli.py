import os
from pathlib import Path
from unittest.mock import patch, MagicMock

from typer.testing import CliRunner

from resume_gen.cli import app

runner = CliRunner()


def test_cli_missing_jd():
    result = runner.invoke(app, [])
    assert result.exit_code != 0


def test_cli_missing_api_key(tmp_path):
    jd_file = tmp_path / "jd.txt"
    jd_file.write_text("招聘数据工程师")

    with patch.dict(os.environ, {}, clear=True):
        result = runner.invoke(app, [
            "--jd", str(jd_file),
            "--base", str(tmp_path / "resume.md"),
        ])
        # Should fail because no API key
        assert result.exit_code != 0


def test_cli_full_flow(tmp_path, monkeypatch):
    jd_file = tmp_path / "jd.txt"
    jd_file.write_text("招聘大数据开发工程师，要求熟悉Spark")
    base_file = tmp_path / "resume.md"
    base_file.write_text("# 简历\n## 技能\n- Spark\n- Flink")
    output_dir = tmp_path / "output"

    mock_resume = "# 张三 | 大数据开发 | 8年\n\n## 技能\n- Spark"
    mock_keyword = "大数据开发"

    with patch("resume_gen.cli.call_claude", return_value=mock_resume), \
         patch("resume_gen.cli.extract_job_keyword", return_value=mock_keyword), \
         patch("resume_gen.cli.save_pdf") as mock_pdf, \
         patch("resume_gen.cli.save_docx") as mock_docx:

        monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
        result = runner.invoke(app, [
            "--jd", str(jd_file),
            "--base", str(base_file),
            "--output", str(output_dir),
        ])
        assert result.exit_code == 0
        # Markdown file should be created
        md_files = list(output_dir.glob("*.md"))
        assert len(md_files) == 1
        assert "大数据开发" in md_files[0].name
        # PDF and Word converters should be called
        mock_pdf.assert_called_once()
        mock_docx.assert_called_once()
