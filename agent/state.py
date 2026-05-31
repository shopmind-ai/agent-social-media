from typing import TypedDict
from utils.usage import TokenUsage


class SocialMediaState(TypedDict):
    # 输入
    product_name: str
    platform: str           # "xiaohongshu" | "douyin" | "wechat"
    tone: str               # "专业" | "活泼" | "种草"
    key_features: list[str]
    # 管道中间状态
    outline: str
    draft_title: str
    draft_content: str
    hashtags: list[str]
    # 输出
    final_title: str
    final_content: str
    suggested_images: list[dict]
    usage: TokenUsage
