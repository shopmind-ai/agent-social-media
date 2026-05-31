from contextlib import asynccontextmanager
from fastapi import FastAPI
from pydantic import BaseModel
from agent.graph import build_graph
from agent.state import SocialMediaState
from utils.startup import check_and_init, log_generation

_graph = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _graph
    check_and_init()
    _graph = build_graph()
    yield


app = FastAPI(title="ShopMind Social Media Agent", version="1.0.0", lifespan=lifespan)


class InvokeRequest(BaseModel):
    product_name: str
    platform: str = "xiaohongshu"   # xiaohongshu | douyin | wechat
    tone: str = "种草"               # 专业 | 活泼 | 种草
    key_features: list[str] = []


@app.post("/invoke")
def invoke(req: InvokeRequest):
    state: SocialMediaState = {
        "product_name":    req.product_name,
        "platform":        req.platform,
        "tone":            req.tone,
        "key_features":    req.key_features,
        "outline":         "",
        "draft_title":     "",
        "draft_content":   "",
        "hashtags":        [],
        "final_title":     "",
        "final_content":   "",
        "suggested_images": [],
        "usage":           {"input_tokens": 0, "output_tokens": 0},
    }
    result = _graph.invoke(state)
    usage = result.get("usage", {"input_tokens": 0, "output_tokens": 0})

    log_generation(
        product_name=req.product_name,
        platform=req.platform,
        tone=req.tone,
        title=result["final_title"],
        content=result["final_content"],
        hashtags=result["hashtags"],
        usage=usage,
    )
    return {
        "title":            result["final_title"],
        "content":          result["final_content"],
        "hashtags":         result["hashtags"],
        "suggested_images": result["suggested_images"],
        "platform":         req.platform,
        "usage":            usage,
    }


@app.get("/health")
def health():
    return {"status": "ok", "service": "agent-social-media"}
