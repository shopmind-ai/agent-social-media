from unittest.mock import patch, MagicMock
from agent.state import SocialMediaState


def _make_state() -> SocialMediaState:
    return {
        "product_name": "专业马拉松跑步鞋", "platform": "xiaohongshu", "tone": "种草",
        "key_features": ["碳纤维中底", "红色"], "outline": "", "draft_title": "",
        "draft_content": "", "hashtags": [], "final_title": "好鞋推荐",
        "final_content": "这双鞋真的好", "suggested_images": [],
        "usage": {"input_tokens": 0, "output_tokens": 0},
    }


def test_media_fetcher_returns_images():
    from agent.media_fetcher import media_fetcher_node
    mock_results = [
        {"asset_id": "abc", "image_url": "https://x.com/shoe.jpg",
         "category": "跑步装备", "tags": ["红色"], "description": "红色跑鞋", "score": 0.91}
    ]
    with patch("agent.media_fetcher.httpx.Client") as mock_client_cls:
        mock_client = MagicMock()
        mock_client.__enter__ = MagicMock(return_value=mock_client)
        mock_client.__exit__ = MagicMock(return_value=False)
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"results": mock_results}
        mock_client.post.return_value = mock_response
        mock_client_cls.return_value = mock_client
        result = media_fetcher_node(_make_state())
    assert len(result["suggested_images"]) == 1
    assert result["suggested_images"][0]["category"] == "跑步装备"


def test_media_fetcher_returns_empty_on_service_down():
    from agent.media_fetcher import media_fetcher_node
    with patch("agent.media_fetcher.httpx.Client") as mock_client_cls:
        mock_client = MagicMock()
        mock_client.__enter__ = MagicMock(return_value=mock_client)
        mock_client.__exit__ = MagicMock(return_value=False)
        mock_client.post.side_effect = Exception("connection refused")
        mock_client_cls.return_value = mock_client
        result = media_fetcher_node(_make_state())
    assert result["suggested_images"] == []


def test_media_fetcher_builds_query_from_product():
    from agent.media_fetcher import media_fetcher_node
    with patch("agent.media_fetcher.httpx.Client") as mock_client_cls:
        mock_client = MagicMock()
        mock_client.__enter__ = MagicMock(return_value=mock_client)
        mock_client.__exit__ = MagicMock(return_value=False)
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"results": []}
        mock_client.post.return_value = mock_response
        mock_client_cls.return_value = mock_client
        media_fetcher_node(_make_state())
    call_json = mock_client.post.call_args[1]["json"]
    assert "query" in call_json
    assert len(call_json["query"]) > 0
