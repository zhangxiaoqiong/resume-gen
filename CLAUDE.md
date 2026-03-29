# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

`resume-gen` is a CLI tool that generates tailored resumes based on a base resume and a job description (JD), using Claude API. It outputs Markdown, PDF, and DOCX formats.

## Commands

```bash
# Install dependencies
pip install -e ".[dev]"        # with dev dependencies (pytest)

# Run all tests
pytest

# Run a single test file
pytest tests/test_cli.py

# Run with coverage
pytest --cov=resume_gen

# Run CLI
resume-gen generate --jd <jd_file>          # from file
resume-gen generate --jd -                  # from stdin
resume-gen generate --jd <jd> --pages 1     # override defaults
```

## Architecture

```
cli.py          # Typer CLI entry, generate command
config.py       # Config loading: cli overrides > env vars > yaml > defaults
llm.py          # Anthropic API client, call_claude, extract_job_keyword
prompt.py       # SYSTEM_PROMPT (Chinese), build_prompt
converter.py    # Markdown → HTML/PDF/DOCX
templates/     # resume.css for PDF styling
output/         # Generated resumes (gitignored)
```

## Config Priority

1. CLI options (`--model`, `--pages`, `--output`, `--base`)
2. Environment variables: `ANTHROPIC_API_KEY`, `ANTHROPIC_BASE_URL`
3. `config.yaml` (gitignored, contains api_key)
4. Defaults in `config.py`

## Key Implementation Notes

- `llm.py:_get_text_content()` skips ThinkingBlock and concatenates TextBlock contents from Claude responses
- `extract_job_keyword()` extracts a 2-4 character job keyword from JD for naming output files
- `converter.py:save_docx()` handles `**bold**` markdown syntax only
- PDF generation uses WeasyPrint via HTML intermediate; CSS path resolved relative to `templates/`
- `config.yaml` is gitignored — never commit API keys
