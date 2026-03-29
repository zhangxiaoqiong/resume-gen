import os

import anthropic


def _client(api_key: str, base_url: str | None = None) -> anthropic.Anthropic:
    """Create Anthropic client, supporting custom base_url from env or config."""
    kwargs = {"api_key": api_key}
    url = base_url or os.environ.get("ANTHROPIC_BASE_URL", "")
    if url:
        kwargs["base_url"] = url
    return anthropic.Anthropic(**kwargs)


def call_claude(
    api_key: str,
    model: str,
    system_prompt: str,
    user_message: str,
    max_tokens: int = 8192,
    base_url: str | None = None,
) -> str:
    """Call Claude API and return the text response."""
    client = _client(api_key, base_url)
    response = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        system=system_prompt,
        messages=[{"role": "user", "content": user_message}],
    )
    return _get_text_content(response)


def _get_text_content(response) -> str:
    """Extract text from response, skipping ThinkingBlock and other non-text blocks.
    Concatenates all TextBlock contents.
    """
    parts = []
    for block in response.content:
        if hasattr(block, "type") and block.type == "text" and block.text:
            parts.append(block.text)
        elif hasattr(block, "text") and block.text:
            # Fallback for blocks with text attr but unknown type
            parts.append(block.text)
    return "\n".join(parts)


def extract_job_keyword(
    api_key: str,
    model: str,
    jd_content: str,
    base_url: str | None = None,
) -> str:
    """Extract a short job keyword from JD for file naming."""
    client = _client(api_key, base_url)
    response = client.messages.create(
        model=model,
        max_tokens=256,
        system="从岗位JD中提取一个2-4个字的岗位关键词，用于文件命名。只输出关键词本身，不要其他文字。例如：数据挖掘、大数据开发、算法工程师。",
        messages=[{"role": "user", "content": jd_content}],
    )
    return _get_text_content(response).strip()
