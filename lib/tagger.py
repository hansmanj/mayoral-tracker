from __future__ import annotations
import json
import os
import anthropic

TOPICS = {
    "mental_health": "Mental Health",
    "crisis_emergency": "Crisis & Emergency",
    "housing_homelessness": "Housing & Homelessness",
    "substance_use": "Substance Use",
}

TOPIC_DESCRIPTIONS = {
    "mental_health": (
        "mental health services, psychiatric care, therapy, counseling, behavioral health, "
        "OMH, inpatient/outpatient mental health, suicide prevention, mental illness"
    ),
    "crisis_emergency": (
        "crisis intervention, emergency response, 911, disaster, public safety incidents, "
        "first responders, emergency management, shooting, crime, violence, overdose emergency"
    ),
    "housing_homelessness": (
        "affordable housing, shelter, homelessness, housing vouchers, eviction, "
        "supportive housing, DHS shelter, rent relief, housing programs"
    ),
    "substance_use": (
        "addiction, substance use disorder, opioids, fentanyl, overdose prevention, "
        "harm reduction, OASAS, naloxone, treatment programs, recovery"
    ),
}


def tag_articles(articles: list) -> dict:
    """
    Send all article titles to Claude in one batch call.
    Returns a dict mapping article.id -> list of topic tag strings.
    Falls back to empty tags if API key is missing or call fails.
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key or not articles:
        return {}

    try:
        # Build the numbered list of titles for Claude
        lines = "\n".join(
            f"{i+1}. [{a.id[:8]}] {a.title}"
            for i, a in enumerate(articles)
        )

        topic_defs = "\n".join(
            f'- "{k}": {v}' for k, v in TOPIC_DESCRIPTIONS.items()
        )

        prompt = f"""You are classifying NYC/NYS government and local news headlines by topic.

Available topic tags (use exact keys):
{topic_defs}

Headlines (format: NUMBER. [ID] TITLE):
{lines}

For each headline, return a JSON object mapping the 8-character ID to an array of matching topic keys.
Only include articles that clearly match at least one topic. Articles with no match should be omitted.
Return ONLY valid JSON, no explanation. Example format:
{{"a1b2c3d4": ["mental_health"], "e5f6g7h8": ["housing_homelessness", "crisis_emergency"]}}"""

        client = anthropic.Anthropic(api_key=api_key)
        message = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=2000,
            messages=[{"role": "user", "content": prompt}],
        )

        raw = message.content[0].text.strip()
        # Strip markdown code fences if present
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        raw = raw.strip()

        id_to_tags = json.loads(raw)

        # Map short IDs back to full article IDs
        short_to_full = {a.id[:8]: a.id for a in articles}
        result = {}
        for short_id, tags in id_to_tags.items():
            full_id = short_to_full.get(short_id)
            if full_id and isinstance(tags, list):
                valid_tags = [t for t in tags if t in TOPICS]
                if valid_tags:
                    result[full_id] = valid_tags

        return result

    except Exception as e:
        # Tagging is best-effort — never break the feed
        print(f"[tagger] error: {e}")
        return {}
