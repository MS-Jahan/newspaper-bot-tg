import html
import os
import json
import traceback
from bs4 import BeautifulSoup
from dotenv import load_dotenv
import telepot
from post import postToTelegraph
from scraper_utils import (
    get_html,
    load_urls_from_file,
    save_urls_to_file,
    append_urls_to_file,
    DEFAULT_HEADERS,
)
from gitt import commit_file

# Constants
BASE_URL = "https://www.kalerkantho.com"
TECHNEWS_URL = f"{BASE_URL}/online/info-tech"
SAVED_URLS_FILE_NAME = "newspaper-bot-urls/kk-science-saved-urls.txt"
__location__ = os.path.realpath(os.path.join(os.getcwd(), os.path.dirname(__file__)))


# Utility Functions
def load_saved_urls(file_path):
    """Loads previously saved URLs from a file."""
    return load_urls_from_file(file_path)


def save_urls(file_path, urls):
    """Saves a list of URLs to a file."""
    save_urls_to_file(file_path, urls)


def append_urls(file_path, urls):
    """Appends new URLs to the saved file."""
    append_urls_to_file(file_path, urls)


def extract_article(page):
    """Returns (headline, author, image, body_html) from the page's NewsArticle JSON-LD block."""
    for script in page.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script.string or "")
        except json.JSONDecodeError:
            continue
        for item in data if isinstance(data, list) else [data]:
            if not isinstance(item, dict) or item.get("@type") != "NewsArticle":
                continue
            authors = item.get("author") or []
            authors = authors if isinstance(authors, list) else [authors]
            images = item.get("image") or []
            image = images[0] if isinstance(images, list) and images else images or ""
            lines = [x.strip() for x in item.get("articleBody", "").splitlines()]
            body = "".join(f"<p>{html.escape(x)}</p>" for x in lines if x)
            if item.get("headline") and body:
                author = ", ".join(a["name"] for a in authors if a.get("name"))
                return item["headline"].strip(), author or "-", image, body
    raise ValueError("No usable NewsArticle block found")


# Main Function
def check_tech_news():
    load_dotenv()

    bot = telepot.Bot(os.getenv("BOT_TOKEN"))
    chat_id = os.getenv("SCIENCE_CHAT_ID")
    saved_urls_file_path = os.path.join(__location__, SAVED_URLS_FILE_NAME)

    prev_urls = load_saved_urls(saved_urls_file_path)
    new_urls = []
    posted_urls = []

    if prev_urls:
        try:
            soup = get_html(TECHNEWS_URL)
            links = soup.find_all("a")

            for element in links:
                href = element.get("href", "")
                if len(href) > 24 and "/online/info-tech/" in href:
                    full_url = f"{BASE_URL}{href}"
                    if full_url not in prev_urls and full_url not in new_urls:
                        new_urls.append(full_url)

            # Trim saved URLs if necessary
            if len(prev_urls) > 300:
                prev_urls = prev_urls[60:]
                save_urls(saved_urls_file_path, prev_urls)

            # Process new URLs
            for i, link in enumerate(new_urls):
                if link not in prev_urls:
                    try:
                        webpage = get_html(link)
                        headline, author_name, image, article = extract_article(webpage)

                        iv_link = postToTelegraph(
                            headline, author_name, image, article, link
                        )

                        text = f"<a href='{iv_link['url']}'>{headline} - কালের কণ্ঠ</a>"
                        bot.sendMessage(chat_id, text, parse_mode="html")
                        posted_urls.append(link)
                    except Exception as e:
                        print(
                            f"[grab_kalerkontho_science_news.py] Error processing link {link}: {traceback.format_exc()}"
                        )

            # Save posted URLs only, so blocked articles are retried next run
            if posted_urls:
                append_urls(saved_urls_file_path, posted_urls)
                commit_file(saved_urls_file_path, "grab_kalerkontho: Added new KK URLs")

        except Exception as e:
            print(
                f"[grab_kalerkontho_science_news.py] Failed to fetch or process tech news: {traceback.format_exc()}"
            )
    else:
        print(
            "[grab_kalerkontho_science_news.py] No saved URLs found or failed to load."
        )


if __name__ == "__main__":
    check_tech_news()
