import re
from agent.state import SocialMediaState

_RULES = [
    (r"全国最好|全球最好|行业第一|销量第一|最好的", "优质"),
    (r"100%好评|100%满意|绝对不会后悔",             "广受好评"),
    (r"治好|治愈|治疗|根治|彻底康复",                "有助于缓解"),
    (r"效果显著|立竿见影|药到病除",                   "效果不错"),
    (r"无任何副作用|零副作用",                        "使用安全"),
    (r"限时[0-9]*[折%]|最后[0-9]*件",               "优惠活动"),
]


def validator_node(state: SocialMediaState) -> SocialMediaState:
    content = state["final_content"]
    for pattern, replacement in _RULES:
        content = re.sub(pattern, replacement, content)
    return {**state, "final_content": content}
