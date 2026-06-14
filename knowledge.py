"""Knowledge and news intelligence for JARVIS."""

import logging
import requests
import xml.etree.ElementTree as ET
from typing import List, Optional
from urllib.parse import quote_plus

logger = logging.getLogger(__name__)

WIKIPEDIA_SEARCH_URL = "https://en.wikipedia.org/w/api.php"
WIKIPEDIA_SUMMARY_URL = "https://en.wikipedia.org/api/rest_v1/page/summary/"
DUCKDUCKGO_INSTANT_URL = "https://api.duckduckgo.com/"
NEWS_RSS_FEEDS = [
    "https://feeds.bbci.co.uk/news/rss.xml",
    "https://www.reutersagency.com/feed/?best-topics=top-news&post_type=best",
    "https://rss.nytimes.com/services/xml/rss/nyt/HomePage.xml",
]


def search_wikipedia_title(query: str) -> Optional[str]:
    """Search Wikipedia for the best matching title for a query."""
    params = {
        "action": "query",
        "format": "json",
        "list": "search",
        "utf8": 1,
        "srsearch": query,
        "srlimit": 1,
    }
    try:
        response = requests.get(WIKIPEDIA_SEARCH_URL, params=params, timeout=8)
        response.raise_for_status()
        search_results = response.json().get("query", {}).get("search", [])
        if not search_results:
            return None
        title = search_results[0].get("title")
        logger.info("Wikipedia search found title: %s", title)
        return title
    except requests.RequestException as error:
        logger.exception("Wikipedia title search failed")
        return None


def fetch_wikipedia_summary(query: str) -> Optional[str]:
    """Fetch a Wikipedia summary for a general knowledge query."""
    title = search_wikipedia_title(query)
    if title is None:
        return None

    try:
        url = f"{WIKIPEDIA_SUMMARY_URL}{quote_plus(title)}"
        response = requests.get(url, timeout=8)
        response.raise_for_status()
        data = response.json()
        extract = data.get("extract")
        if extract:
            logger.info("Fetched Wikipedia summary for %s", title)
            return f"According to public knowledge sources, {extract}"
    except requests.RequestException as error:
        logger.exception("Wikipedia summary fetch failed")
    return None


def fetch_duckduckgo_answer(query: str) -> Optional[str]:
    """Fetch a quick fact answer from DuckDuckGo's instant answer API."""
    params = {
        "q": query,
        "format": "json",
        "no_html": 1,
        "skip_disambig": 1,
    }
    try:
        response = requests.get(DUCKDUCKGO_INSTANT_URL, params=params, timeout=8)
        response.raise_for_status()
        data = response.json()
        answer = data.get("Answer") or data.get("AbstractText") or data.get("Definition")
        if answer:
            logger.info("DuckDuckGo instant answer found")
            return f"According to public sources, {answer}"

        related = data.get("RelatedTopics", [])
        if related and isinstance(related, list):
            first = related[0]
            related_text = first.get("Text") or first.get("Name")
            if related_text:
                logger.info("DuckDuckGo related topic found")
                return f"I found additional information: {related_text}"
    except requests.RequestException as error:
        logger.exception("DuckDuckGo instant answer fetch failed")
    return None


def parse_rss_feed(url: str) -> List[dict]:
    """Parse RSS items from a feed URL and return headline entries."""
    headlines = []
    try:
        response = requests.get(url, timeout=8)
        response.raise_for_status()
        root = ET.fromstring(response.content)
        for item in root.findall(".//item")[:5]:
            title = item.findtext("title", default="")
            link = item.findtext("link", default="")
            headlines.append({"title": title.strip(), "link": link.strip()})
    except (requests.RequestException, ET.ParseError) as error:
        logger.warning("Failed to parse RSS feed %s: %s", url, error)
    return headlines


def get_latest_news() -> str:
    """Fetch the latest headlines from multiple global news sources."""
    stories = []
    for feed in NEWS_RSS_FEEDS:
        stories.extend(parse_rss_feed(feed))
        if len(stories) >= 7:
            break

    if not stories:
        logger.warning("No news stories were retrieved")
        return "I could not fetch news headlines right now, but I am still listening."

    summary = "Here are the latest world news headlines: "
    summary += " ".join(f"{index + 1}. {item['title']}" for index, item in enumerate(stories[:7]))
    logger.info("Latest news summary prepared")
    return summary


def is_factual_query(query: str) -> bool:
    """Detect whether the user query should be answered with encyclopedia knowledge."""
    lower = query.lower().strip()
    factual_triggers = [
        "who",
        "what",
        "when",
        "where",
        "why",
        "how",
        "which",
        "define",
        "explain",
        "tell me",
        "history of",
        "what happened",
        "latest news",
        "news",
        "facts about",
        "information on",
    ]
    return any(lower.startswith(trigger) or trigger in lower for trigger in factual_triggers)


def answer_knowledge_query(query: str) -> Optional[str]:
    """Return a knowledge-based response for general questions."""
    lower_query = query.lower()
    if "news" in lower_query or "headlines" in lower_query:
        return get_latest_news()

    if is_factual_query(query) or query.endswith("?"):
        summary = fetch_wikipedia_summary(query)
        if summary:
            return summary

        instant_answer = fetch_duckduckgo_answer(query)
        if instant_answer:
            return instant_answer

        logger.info("No direct encyclopedia or instant answer found")
        return (
            "I am searching my world knowledge base, but I could not find a precise answer for that query right now. "
            "Please try a slightly different phrasing, or I can open a search for you."
        )

    return None
