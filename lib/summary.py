from __future__ import annotations
import os
import anthropic


def generate_summary(articles: list) -> str:
    """
    Generate a 3-5 sentence plain-English summary of current NYC/NYS news
    using the top 20 most recent article headlines.
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return ""

    try:
        headlines = "\n".join(
            f"- [{a.source_label}] {a.title}" for a in articles[:20]
        )

        client = anthropic.Anthropic(api_key=api_key)
        message = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=300,
            messages=[{
                "role": "user",
                "content": (
                    "Here are the latest headlines from NYC and NYS government "
                    "and local news sources:\n\n"
                    f"{headlines}\n\n"
                    "Write a concise 3-5 sentence plain-English summary of what's going on "
                    "right now across NYC and New York State. Focus on themes and notable "
                    "developments. Do not use bullet points — write in flowing prose."
                ),
            }],
        )
        return message.content[0].text
    except Exception:
        return ""
