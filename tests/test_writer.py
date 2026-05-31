from unittest.mock import patch, MagicMock
from agent.state import SocialMediaState


def _make_state(platform="xiaohongshu") -> SocialMediaState:
    return {
        "product_name": "专业马拉松跑步鞋",
        "platform": platform,
        "tone": "种草",
        "key_features": ["碳纤维中底", "轻量"],
        "outline": "核心卖点：轻量碳板\n目标受众：跑马爱好者\n角度：PB经历",
        "draft_title": "", "draft_content": "",
        "hashtags": [], "final_title": "", "final_content": "",
        "suggested_images": [],
        "usage": {"input_tokens": 0, "output_tokens": 0},
    }


def test_writer_returns_title_and_content():
    from agent.writer import writer_node
    mock_resp = MagicMock()
    mock_resp.content = "标题：这双鞋让我PB了！\n\n正文：姐妹们这双跑鞋真的绝了..."
    mock_resp.usage_metadata = {"input_tokens": 500, "output_tokens": 200}
    with patch("agent.writer.get_llm") as mock_llm:
        mock_llm.return_value.invoke.return_value = mock_resp
        result = writer_node(_make_state("xiaohongshu"))
    assert len(result["draft_title"]) > 0
    assert len(result["draft_content"]) > 0
    assert result["usage"]["input_tokens"] == 500


def test_writer_douyin_uses_short_format():
    from agent.writer import writer_node
    mock_resp = MagicMock()
    mock_resp.content = "标题：碳板跑鞋实测\n\n正文：今天测评一双性价比炸裂的跑步鞋..."
    mock_resp.usage_metadata = {"input_tokens": 400, "output_tokens": 150}
    with patch("agent.writer.get_llm") as mock_llm:
        mock_llm.return_value.invoke.return_value = mock_resp
        result = writer_node(_make_state("douyin"))
    call_args = mock_llm.return_value.invoke.call_args[0][0]
    assert "抖音" in call_args or "短视频" in call_args


def test_writer_wechat_uses_formal_format():
    from agent.writer import writer_node
    mock_resp = MagicMock()
    mock_resp.content = "标题：深度测评：这款碳板跑鞋值得买吗\n\n正文：作为一名跑步爱好者..."
    mock_resp.usage_metadata = {"input_tokens": 600, "output_tokens": 300}
    with patch("agent.writer.get_llm") as mock_llm:
        mock_llm.return_value.invoke.return_value = mock_resp
        result = writer_node(_make_state("wechat"))
    call_args = mock_llm.return_value.invoke.call_args[0][0]
    assert "微信" in call_args or "公众号" in call_args


def test_writer_falls_back_on_unknown_platform():
    from agent.writer import writer_node
    mock_resp = MagicMock()
    mock_resp.content = "标题：好产品推荐\n\n正文：这款产品非常好用..."
    mock_resp.usage_metadata = {"input_tokens": 300, "output_tokens": 100}
    with patch("agent.writer.get_llm") as mock_llm:
        mock_llm.return_value.invoke.return_value = mock_resp
        result = writer_node({**_make_state(), "platform": "unknown"})
    assert len(result["draft_title"]) > 0
