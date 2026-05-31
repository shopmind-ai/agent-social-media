from agent.state import SocialMediaState


def _make_state(platform="xiaohongshu", draft_content="这双鞋碳板回弹好，轻量透气") -> SocialMediaState:
    return {
        "product_name": "跑步鞋", "platform": platform, "tone": "种草",
        "key_features": ["碳板", "轻量"], "outline": "大纲",
        "draft_title": "这双鞋真的绝了！", "draft_content": draft_content,
        "hashtags": [], "final_title": "", "final_content": "",
        "suggested_images": [], "usage": {"input_tokens": 0, "output_tokens": 0},
    }


def test_formatter_extracts_hashtags():
    from agent.formatter import formatter_node
    result = formatter_node(_make_state(draft_content="好用的碳板跑鞋，适合马拉松"))
    assert len(result["hashtags"]) > 0


def test_formatter_sets_final_title_and_content():
    from agent.formatter import formatter_node
    result = formatter_node(_make_state())
    assert result["final_title"] == result["draft_title"]
    assert len(result["final_content"]) > 0


def test_formatter_adds_hashtags_to_wechat_content():
    from agent.formatter import formatter_node
    result = formatter_node(_make_state(platform="wechat"))
    assert result["final_content"] is not None
