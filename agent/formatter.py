from agent.state import SocialMediaState

_SPORT_TAGS = ["跑步", "马拉松", "健身", "运动装备", "户外", "露营", "瑜伽",
               "运动好物", "装备推荐", "运动生活"]


def _extract_hashtags(product_name: str, key_features: list[str], content: str) -> list[str]:
    tags = set()
    text = f"{product_name} {' '.join(key_features)} {content}"
    for tag in _SPORT_TAGS:
        if tag in text:
            tags.add(f"#{tag}")
    if "鞋" in product_name:
        tags.add(f"#{product_name.split('鞋')[0]}鞋")
    else:
        tags.add(f"#{product_name[:4]}")
    tags.add("#运动好物")
    tags.add("#好物推荐")
    return list(tags)[:8]


def _add_platform_hashtags(content: str, hashtags: list[str], platform: str) -> str:
    tags_str = " ".join(hashtags)
    if platform in ("xiaohongshu", "douyin"):
        return f"{content}\n\n{tags_str}"
    return content


def formatter_node(state: SocialMediaState) -> SocialMediaState:
    hashtags = _extract_hashtags(
        state["product_name"], state["key_features"], state["draft_content"]
    )
    final_content = _add_platform_hashtags(
        state["draft_content"], hashtags, state["platform"]
    )
    return {
        **state,
        "hashtags": hashtags,
        "final_title": state["draft_title"],
        "final_content": final_content,
    }
