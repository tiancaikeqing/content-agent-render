import os
from openai import OpenAI

from prompts import (
    SYSTEM_PROMPT,
    EXPAND_TOPIC_PROMPT,
    LONG_ARTICLE_PROMPT,
    XIAOHONGSHU_PROMPT,
    WECHAT_SUMMARY_PROMPT,
    VIDEO_SCRIPT_PROMPT,
    QUALITY_CHECK_PROMPT,
)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

if not OPENAI_API_KEY:
    raise RuntimeError("未检测到 OPENAI_API_KEY，请在 Render 环境变量中配置")

client = OpenAI(
    api_key=OPENAI_API_KEY,
    base_url=OPENAI_BASE_URL,
)


def chat(prompt: str, temperature: float = 0.7) -> str:
    response = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        temperature=temperature,
    )
    content = response.choices[0].message.content
    return (content or "").strip()


class ContentAgent:
    def run(self, topic: str, audience: str, tone: str, platform_focus: str) -> dict:
        expanded_angle = chat(
            EXPAND_TOPIC_PROMPT.format(topic=topic, audience=audience),
            temperature=0.7,
        )

        long_article = chat(
            LONG_ARTICLE_PROMPT.format(
                topic=topic,
                expanded_angle=expanded_angle,
                audience=audience,
                tone=tone,
            ),
            temperature=0.8,
        )

        xiaohongshu_post = chat(
            XIAOHONGSHU_PROMPT.format(long_article=long_article),
            temperature=0.9,
        )

        wechat_summary = chat(
            WECHAT_SUMMARY_PROMPT.format(long_article=long_article),
            temperature=0.5,
        )

        video_script = chat(
            VIDEO_SCRIPT_PROMPT.format(long_article=long_article),
            temperature=0.8,
        )

        quality_report = chat(
            QUALITY_CHECK_PROMPT.format(
                topic=topic,
                long_article=long_article,
                xiaohongshu_post=xiaohongshu_post,
                wechat_summary=wechat_summary,
                video_script=video_script,
            ),
            temperature=0.3,
        )

        return {
            "topic": topic,
            "expanded_angle": expanded_angle,
            "long_article": long_article,
            "xiaohongshu_post": xiaohongshu_post,
            "wechat_summary": wechat_summary,
            "video_script": video_script,
            "quality_report": quality_report,
            "metadata": {
                "audience": audience,
                "tone": tone,
                "platform_focus": platform_focus,
                "model": OPENAI_MODEL,
            },
        }
