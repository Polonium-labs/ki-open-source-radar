import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
import feedparser
from google import genai

# --- KONFIGURATION ---
FEEDS = [
    "https://huggingface.co/blog/feed.xml",
    "https://www.reddit.com/r/LocalLLaMA/top/.rss?t=day",
    "https://github.blog/changelog/label/copilot/feed/",
]

KEYWORDS = [
    "open source",
    "open-source",
    "release",
    "model",
    "weights",
    "llm",
    "agent",
    "local",
    "gguf",
    "benchmark",
    "framework",
    "api",
    "github",
]

MAX_ITEMS_PER_FEED = 6
MAX_ITEMS_PER_RUN = 18
SEEN_FILE = Path("data/seen_items.json")
OUTPUT_FILE = Path("output/latest_digest.md")
MODEL_NAME = "gemini-3.8-flash"


def load_seen_urls() -> set[str]:
    if not SEEN_FILE.exists():
        return set()
    try:
        data = json.loads(SEEN_FILE.read_text(encoding="utf-8"))
        urls = data.get("urls", [])
        return {str(u).strip() for u in urls if str(u).strip()}
    except (json.JSONDecodeError, OSError):
        return set()


def save_seen_urls(urls: set[str]) -> None:
    SEEN_FILE.parent.mkdir(parents=True, exist_ok=True)
    trimmed = sorted(urls)[-1000:]
    SEEN_FILE.write_text(
        json.dumps({"urls": trimmed}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def clean_html(raw_text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", raw_text or "")
    text = re.sub(r"\s+", " ", text).strip()
    return text[:600]


def matches_keywords(title: str, summary: str) -> bool:
    combined = f"{title} {summary}".lower()
    return any(kw in combined for kw in KEYWORDS)


def fetch_new_items(seen_urls: set[str]) -> list[dict]:
    collected_items: list[dict] = []

    for feed_url in FEEDS:
        if len(collected_items) >= MAX_ITEMS_PER_RUN:
            break

        try:
            parsed = feedparser.parse(feed_url)
        except Exception as exc:
            print(f"Warnung: Feed konnte nicht gelesen werden ({feed_url}): {exc}")
            continue

        source_title = str(parsed.feed.get("title", feed_url)).strip()
        feed_matches = 0

        for entry in getattr(parsed, "entries", []):
            link = str(entry.get("link", "")).strip()
            title = re.sub(r"\s+", " ", str(entry.get("title", "")).strip())
            raw_summary = entry.get("summary", "") or entry.get("description", "")
            summary = clean_html(str(raw_summary))

            if not link or not title or link in seen_urls:
                continue

            seen_urls.add(link)

            if matches_keywords(title, summary):
                collected_items.append(
                    {
                        "source": source_title,
                        "title": title,
                        "link": link,
                        "summary": summary,
                    }
                )
                feed_matches += 1

            if feed_matches >= MAX_ITEMS_PER_FEED or len(collected_items) >= MAX_ITEMS_PER_RUN:
                break

    return collected_items


def generate_digest_with_gemini(items: list[dict]) -> str:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Umgebungsvariable GEMINI_API_KEY fehlt.")

    client = genai.Client(api_key=api_key)

    items_payload = json.dumps(items, ensure_ascii=False, indent=2)
    prompt = f"""Du bist der Redakteur eines kompakten deutschsprachigen Tech-Newsletters ("KI & Open-Source Radar").
Analysiere die folgenden neuen RSS-Einträge. Wähle die 5 bis 8 technisch relevantesten Releases, Tools oder Open-Source-News aus (ignoriere reines Marketing, Fragen ohne Projektbezug oder Duplikate).

Regeln:
1. Nutze AUSSCHLIESSLICH Fakten, Titel und URLs aus den gelieferten Rohdaten. Erfinde nichts hinzu.
2. Schreibe klar, präzise und ohne Floskeln auf Deutsch.
3. Beginne SOFORT mit dem ersten `###`-Eintrag – ohne Einleitungs- oder Abschlusssatz.
4. Jeder Eintrag MUSS exakt dieses Markdown-Format mit klickbarem Link haben:

### [Exakter Titel aus den Rohdaten](Exakte link-URL aus den Rohdaten)
- **Quelle:** Name der Quelle
- **Was es macht:** 1–2 prägnante Sätze zum technischen Nutzen.
- **Warum relevant:** 1 Satz für Entwickler oder KI-Anwender.

Hier sind die Rohdaten:
{items_payload}
"""

    interaction = client.interactions.create(
        model=MODEL_NAME,
        input=prompt,
    )

    output_text = getattr(interaction, "output_text", None)
    if isinstance(output_text, str) and output_text.strip():
        return output_text.strip()

    outputs = getattr(interaction, "outputs", None) or []
    parts = []
    for out in outputs:
        txt = getattr(out, "text", None)
        if isinstance(txt, str) and txt.strip():
            parts.append(txt.strip())
    return "\n\n".join(parts).strip()


def main() -> None:
    seen_urls = load_seen_urls()
    new_items = fetch_new_items(seen_urls)

    save_seen_urls(seen_urls)

    if not new_items:
        print("Keine neuen relevanten Einträge gefunden. Kein API-Aufruf nötig.")
        return

    print(f"{len(new_items)} relevante Einträge gefunden. Starte Gemini-Aufbereitung...")
    digest_body = generate_digest_with_gemini(new_items)

    if not digest_body:
        print("Leere Antwort von Gemini erhalten. Datei wird nicht überschrieben.")
        return

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    full_markdown = (
        f"# KI & Open-Source Radar – {today}\n\n"
        f"_Automatisch kuratierte Auswahl aus {len(new_items)} geprüften Neuerscheinungen._\n\n"
        f"---\n\n"
        f"{digest_body}\n"
    )

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(full_markdown, encoding="utf-8")
    print(f"Digest erfolgreich gespeichert unter: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
