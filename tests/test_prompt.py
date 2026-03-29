from resume_gen.prompt import build_prompt


def test_build_prompt_contains_jd():
    result = build_prompt(
        jd_content="需要熟悉Spark和Flink",
        resume_content="# 我的简历\n技能：Spark",
        pages=2,
    )
    assert "需要熟悉Spark和Flink" in result
    assert "我的简历" in result


def test_build_prompt_contains_pages_constraint():
    result = build_prompt(
        jd_content="JD内容",
        resume_content="简历内容",
        pages=3,
    )
    assert "3" in result


def test_build_prompt_has_no_fabrication_rule():
    result = build_prompt(
        jd_content="JD",
        resume_content="简历",
        pages=2,
    )
    assert "不可编造" in result or "禁止编造" in result
