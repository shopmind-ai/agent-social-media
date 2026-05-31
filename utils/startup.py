import psycopg2
from config import DATABASE_URL

_DDL = """
CREATE TABLE IF NOT EXISTS content_history (
    id           SERIAL PRIMARY KEY,
    request_id   VARCHAR(36) UNIQUE NOT NULL DEFAULT gen_random_uuid()::text,
    product_name VARCHAR(200) NOT NULL,
    platform     VARCHAR(20)  NOT NULL,
    tone         VARCHAR(20)  NOT NULL,
    title        TEXT,
    content      TEXT,
    hashtags     TEXT[] DEFAULT '{}',
    input_tokens  INTEGER DEFAULT 0,
    output_tokens INTEGER DEFAULT 0,
    created_at   TIMESTAMPTZ DEFAULT NOW()
);
"""


def check_and_init():
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is not set.")
    conn = psycopg2.connect(DATABASE_URL)
    try:
        with conn.cursor() as cur:
            cur.execute(_DDL)
        conn.commit()
        print("[startup] agent-social-media DB initialized.")
    finally:
        conn.close()


def log_generation(product_name: str, platform: str, tone: str,
                   title: str, content: str, hashtags: list[str], usage: dict):
    conn = psycopg2.connect(DATABASE_URL)
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO content_history "
                "(product_name, platform, tone, title, content, hashtags, input_tokens, output_tokens) "
                "VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
                (product_name, platform, tone, title, content, hashtags,
                 usage.get("input_tokens", 0), usage.get("output_tokens", 0))
            )
        conn.commit()
    finally:
        conn.close()
