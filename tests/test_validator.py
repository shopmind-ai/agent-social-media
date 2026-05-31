from agent.state import SocialMediaState


def _make_state(title="好产品", content="这是一款很好的跑鞋") -> SocialMediaState:
    return {
        "product_name": "跑步鞋", "platform": "xiaohongshu", "tone": "种草",
        "key_features": [], "outline": "", "draft_title": title, "draft_content": content,
        "hashtags": ["跑步"], "final_title": title, "final_content": content,
        "suggested_images": [], "usage": {"input_tokens": 0, "output_tokens": 0},
    }


def test_validator_passes_clean_content():
    from agent.validator import validator_node
    result = validator_node(_make_state(content="这双跑鞋碳板回弹好，轻量透气，很适合长跑。"))
    assert result["final_content"] == "这双跑鞋碳板回弹好，轻量透气，很适合长跑。"


def test_validator_replaces_prohibited_superlatives():
    from agent.validator import validator_node
    result = validator_node(_make_state(content="全国最好的跑鞋，没有之一！"))
    assert "全国最好" not in result["final_content"]


def test_validator_replaces_false_medical_claims():
    from agent.validator import validator_node
    result = validator_node(_make_state(content="穿上这双鞋能治好膝盖疼痛，效果显著。"))
    assert "治好" not in result["final_content"]


def test_validator_replaces_absolute_claims():
    from agent.validator import validator_node
    result = validator_node(_make_state(content="100%好评，绝对不会后悔购买！"))
    assert "100%好评" not in result["final_content"]
