import sys
from datetime import date
from pathlib import Path
from typing import Optional

import typer

from resume_gen.config import load_config
from resume_gen.prompt import SYSTEM_PROMPT, build_prompt
from resume_gen.llm import call_claude, extract_job_keyword
from resume_gen.converter import save_markdown, save_pdf, save_docx

app = typer.Typer(help="根据岗位JD生成定制化简历")


@app.command()
def generate(
    jd: str = typer.Option(..., help="JD文件路径，使用 '-' 从stdin读取"),
    base: Optional[str] = typer.Option(None, help="基础简历路径"),
    pages: Optional[int] = typer.Option(None, help="页数限制（默认2）"),
    model: Optional[str] = typer.Option(None, help="Claude模型ID"),
    output: Optional[str] = typer.Option(None, help="输出目录"),
    config_path: str = typer.Option("config.yaml", help="配置文件路径"),
) -> None:
    """根据岗位JD，从基础简历生成高匹配度的定制简历。"""
    # Load config
    cli_overrides = {}
    if model:
        cli_overrides["model"] = model
    if pages:
        cli_overrides["default_pages"] = pages
    if output:
        cli_overrides["output_dir"] = output
    if base:
        cli_overrides["base_resume"] = base

    cfg = load_config(config_path=config_path, cli_overrides=cli_overrides)

    # Validate API key
    if not cfg["api_key"]:
        typer.echo("错误：未配置API key。请设置环境变量 ANTHROPIC_API_KEY 或在 config.yaml 中配置。", err=True)
        raise typer.Exit(code=1)

    # Read JD
    if jd == "-":
        jd_content = sys.stdin.read()
    else:
        jd_path = Path(jd)
        if not jd_path.exists():
            typer.echo(f"错误：JD文件不存在：{jd}", err=True)
            raise typer.Exit(code=1)
        jd_content = jd_path.read_text(encoding="utf-8")

    # Read base resume
    base_path = Path(cfg["base_resume"])
    if not base_path.exists():
        typer.echo(f"错误：基础简历不存在：{cfg['base_resume']}", err=True)
        raise typer.Exit(code=1)
    resume_content = base_path.read_text(encoding="utf-8")

    # Build prompt and call Claude
    typer.echo("正在分析JD并生成简历...")
    user_message = build_prompt(jd_content, resume_content, cfg["default_pages"])
    md_result = call_claude(
        api_key=cfg["api_key"],
        model=cfg["model"],
        system_prompt=SYSTEM_PROMPT,
        user_message=user_message,
        base_url=cfg.get("base_url"),
    )

    # Extract job keyword for filename
    keyword = extract_job_keyword(
        api_key=cfg["api_key"],
        model=cfg["model"],
        jd_content=jd_content,
        base_url=cfg.get("base_url"),
    )

    # Prepare output
    output_dir = Path(cfg["output_dir"])
    output_dir.mkdir(parents=True, exist_ok=True)

    today = date.today().strftime("%Y%m%d")
    base_name = f"resume_{keyword}_{today}"

    md_path = output_dir / f"{base_name}.md"
    pdf_path = output_dir / f"{base_name}.pdf"
    docx_path = output_dir / f"{base_name}.docx"

    # Save all formats
    save_markdown(md_result, str(md_path))
    typer.echo(f"  Markdown: {md_path}")

    css_path = str(Path(__file__).parent.parent / "templates" / "resume.css")
    save_pdf(md_result, str(pdf_path), css_path)
    typer.echo(f"  PDF:      {pdf_path}")

    save_docx(md_result, str(docx_path))
    typer.echo(f"  Word:     {docx_path}")

    typer.echo("简历生成完成！")
