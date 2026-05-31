import httpx
from agent.state import SocialMediaState
from config import MEDIA_LIBRARY_URL


def _build_query(state: SocialMediaState) -> str:
    parts = [state["product_name"]] + state["key_features"][:2]
    return " ".join(parts)


def media_fetcher_node(state: SocialMediaState) -> SocialMediaState:
    """Call media library to get relevant product images. Fails silently."""
    query = _build_query(state)
    try:
        with httpx.Client(timeout=5.0) as client:
            resp = client.post(
                f"{MEDIA_LIBRARY_URL}/invoke",
                json={"action": "search", "query": query, "limit": 3},
            )
            if resp.status_code == 200:
                images = resp.json().get("results", [])
                return {**state, "suggested_images": images}
    except Exception:
        pass
    return {**state, "suggested_images": []}
