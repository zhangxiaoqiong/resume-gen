from unittest.mock import MagicMock, patch

from resume_gen.llm import call_claude, extract_job_keyword


def test_call_claude_returns_text():
    mock_response = MagicMock()
    mock_response.content = [MagicMock(text="# 生成的简历\n内容")]

    with patch("resume_gen.llm.anthropic.Anthropic") as MockClient:
        client_instance = MockClient.return_value
        client_instance.messages.create.return_value = mock_response

        result = call_claude(
            api_key="test-key",
            model="claude-opus-4-6",
            system_prompt="你是专家",
            user_message="生成简历",
        )
        assert result == "# 生成的简历\n内容"
        client_instance.messages.create.assert_called_once()


def test_extract_job_keyword():
    mock_response = MagicMock()
    mock_response.content = [MagicMock(text="数据挖掘")]

    with patch("resume_gen.llm.anthropic.Anthropic") as MockClient:
        client_instance = MockClient.return_value
        client_instance.messages.create.return_value = mock_response

        result = extract_job_keyword(
            api_key="test-key",
            model="claude-opus-4-6",
            jd_content="招聘数据挖掘工程师...",
        )
        assert result == "数据挖掘"
