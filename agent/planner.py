from agent.state import SocialMediaState
from config import get_llm
from utils.usage import accumulate

_PLATFORM_NAMES = {
    "xiaohongshu": "小红书",
    "douyin": "抖音",
    "wechat": "微信公众号",
}

_PROMPT = """你是一名资深{platform}内容策划，擅长{tone}风格的电商内容。
分析以下商品信息，制定内容创作大纲：

商品名称：{product_name}
主要特点：{features}
内容基调：{tone}

请输出大纲，包含：
1. 核心卖点（3个，突出{features}）
2. 目标受众描述（谁会买、有什么痛点）
3. 内容切入角度（从哪个场景/故事切入更吸引人）
4. 适合的话题标签（5-8个，格式如：跑步装备、马拉松、运动好物）"""


def planner_node(state: SocialMediaState) -> SocialMediaState:
    llm = get_llm()
    platform_name = _PLATFORM_NAMES.get(state["platform"], state["platform"])
    features_str = "、".join(state["key_features"]) if state["key_features"] else "高品质"

    prompt = _PROMPT.format(
        platform=platform_name,
        tone=state["tone"],
        product_name=state["product_name"],
        features=features_str,
    )
    response = llm.invoke(prompt)
    usage = accumulate(state, response)
    return {**state, "outline": response.content, "usage": usage}
