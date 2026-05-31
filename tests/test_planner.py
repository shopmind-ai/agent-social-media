from unittest.mock import patch, MagicMock
from agent.state import SocialMediaState


def _make_state(**kwargs) -> SocialMediaState:
    defaults = {
        "product_name": "专业马拉松跑步鞋",
        "platform": "xiaohongshu",
        "tone": "种草",
        "key_features": ["碳纤维中底", "轻量"],
        "outline": "", "draft_title": "", "draft_content": "",
        "hashtags": [], "final_title": "", "final_content": "",
        "suggested_images": [],
        "usage": {"input_tokens": 0, "output_tokens": 0},
    }
    return {**defaults, **kwargs}


def test_planner_returns_outline():
    from agent.planner import planner_node
    mock_resp = MagicMock()
    mock_resp.content = "核心卖点：碳纤维中底回弹好\n目标受众：马拉松爱好者\n内容角度：从PB经历切入"
    mock_resp.usage_metadata = {"input_tokens": 300, "output_tokens": 80}
    with patch("agent.planner.get_llm") as mock_llm:
        mock_llm.return_value.invoke.return_value = mock_resp
        result = planner_node(_make_state())
    assert len(result["outline"]) > 0
    assert "碳纤维" in result["outline"]
    assert result["usage"]["input_tokens"] == 300


def test_planner_includes_platform_in_prompt():
    from agent.planner import planner_node
    mock_resp = MagicMock()
    mock_resp.content = "小红书风格大纲"
    mock_resp.usage_metadata = {"input_tokens": 200, "output_tokens": 50}
    with patch("agent.planner.get_llm") as mock_llm:
        mock_llm.return_value.invoke.return_value = mock_resp
        planner_node(_make_state(platform="xiaohongshu"))
    call_args = mock_llm.return_value.invoke.call_args[0][0]
    assert "小红书" in call_args


def test_planner_accumulates_usage():
    from agent.planner import planner_node
    mock_resp = MagicMock()
    mock_resp.content = "大纲内容"
    mock_resp.usage_metadata = {"input_tokens": 200, "output_tokens": 60}
    with patch("agent.planner.get_llm") as mock_llm:
        mock_llm.return_value.invoke.return_value = mock_resp
        result = planner_node(_make_state(usage={"input_tokens": 100, "output_tokens": 20}))
    assert result["usage"]["input_tokens"] == 300
    assert result["usage"]["output_tokens"] == 80
