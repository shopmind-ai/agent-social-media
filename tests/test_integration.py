import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    with patch("utils.startup.check_and_init"), \
         patch("utils.startup.log_generation"):
        import importlib
        import main as m
        importlib.reload(m)

        def fake_invoke(state):
            from agent.formatter import formatter_node
            from agent.validator import validator_node
            state = {**state,
                     "outline": "大纲内容",
                     "draft_title": "好鞋推荐！",
                     "draft_content": "这双碳板跑鞋真的好用，强烈推荐！",
                     "usage": {"input_tokens": 800, "output_tokens": 250}}
            state = formatter_node(state)
            state = validator_node(state)
            return {**state, "suggested_images": []}

        mock_graph = MagicMock()
        mock_graph.invoke.side_effect = fake_invoke
        m._graph = mock_graph
        yield TestClient(m.app)


def test_invoke_returns_complete_response(client):
    resp = client.post("/invoke", json={
        "product_name": "专业马拉松跑步鞋",
        "platform": "xiaohongshu",
        "tone": "种草",
        "key_features": ["碳纤维中底", "轻量"],
    })
    assert resp.status_code == 200
    body = resp.json()
    assert "title" in body
    assert "content" in body
    assert "hashtags" in body
    assert "suggested_images" in body
    assert "usage" in body
    assert body["platform"] == "xiaohongshu"


def test_invoke_default_platform_is_xiaohongshu(client):
    resp = client.post("/invoke", json={"product_name": "跑步鞋"})
    assert resp.json()["platform"] == "xiaohongshu"


def test_invoke_douyin_platform(client):
    resp = client.post("/invoke", json={"product_name": "跑步鞋", "platform": "douyin"})
    assert resp.status_code == 200
    assert resp.json()["platform"] == "douyin"


def test_invoke_usage_tracked(client):
    resp = client.post("/invoke", json={"product_name": "跑步鞋", "platform": "wechat"})
    usage = resp.json()["usage"]
    assert usage["input_tokens"] == 800
    assert usage["output_tokens"] == 250


def test_health_endpoint(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["service"] == "agent-social-media"
