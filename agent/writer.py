from agent.state import SocialMediaState
from config import get_llm
from utils.usage import accumulate

_PROMPTS = {
    "xiaohongshu": """根据以下大纲，写一篇小红书种草文章：

{outline}

商品：{product_name}，特点：{features}，基调：{tone}

要求：
- 标题：15-20字，含emoji，吸睛，以"标题："开头
- 正文：300-500字，多用emoji，语气活泼亲切，分点描述亮点
- 结尾引导互动
- 格式：先写"标题：xxx"，空一行，再写"正文：xxx"

只输出标题和正文，不要有其他解释。""",

    "douyin": """根据以下大纲，写一段抖音短视频口播文案：

{outline}

商品：{product_name}，特点：{features}，基调：{tone}

要求：
- 标题：10-15字，直接抛出痛点或惊喜，以"标题："开头
- 正文：150-200字，开头3句抓住注意力，口语化
- 结尾有行动号召
- 格式：先写"标题：xxx"，空一行，再写"正文：xxx"

只输出标题和正文，不要有其他解释。""",

    "wechat": """根据以下大纲，写一篇微信公众号测评文章：

{outline}

商品：{product_name}，特点：{features}，基调：{tone}

要求：
- 标题：20-30字，权威感强（用"深度测评""实测""值得买吗"），以"标题："开头
- 正文：600-800字，段落清晰，有小标题，语气专业客观
- 结尾给出明确购买建议
- 格式：先写"标题：xxx"，空一行，再写"正文：xxx"

只输出标题和正文，不要有其他解释。""",
}

_DEFAULT_PROMPT = _PROMPTS["xiaohongshu"]


def _parse_title_content(raw: str) -> tuple[str, str]:
    title, content = "", raw
    lines = raw.strip().split("\n")
    for i, line in enumerate(lines):
        if line.startswith("标题："):
            title = line.replace("标题：", "").strip()
            content = "\n".join(lines[i + 1:]).lstrip("\n").replace("正文：", "", 1).strip()
            break
    return title, content


def writer_node(state: SocialMediaState) -> SocialMediaState:
    llm = get_llm()
    prompt_template = _PROMPTS.get(state["platform"], _DEFAULT_PROMPT)
    features_str = "、".join(state["key_features"]) if state["key_features"] else "高品质"

    prompt = prompt_template.format(
        outline=state["outline"],
        product_name=state["product_name"],
        features=features_str,
        tone=state["tone"],
    )
    response = llm.invoke(prompt)
    usage = accumulate(state, response)
    title, content = _parse_title_content(response.content)
    return {**state, "draft_title": title, "draft_content": content, "usage": usage}
