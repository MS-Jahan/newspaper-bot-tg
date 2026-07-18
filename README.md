# Newspaper Bot TG

Telegram bot that scrapes Bangladeshi news and university notices and posts Instant-View / Telegraph links to configured channels.

![Project overview](docs/screenshots/hero.png)

## Overview

Scheduled scrapers pull headlines from Prothom Alo, BBC Bangla, Kaler Kantho, Ridmik, and National University notices, then publish readable posts to Telegram. Proxies help reach blocked sources; a Cloudflare Worker can trigger GitHub Actions every 30 minutes as a reliable cron.

## Links

- **Repo:** https://github.com/MS-Jahan/newspaper-bot-tg
- **Live demo:** self-hosted Telegram bot (no public web UI) — run locally or via Actions + Cloudflare Worker
- **Related:** [Cloudflare Worker README](cloudflare-worker/README.md), [Telegraph API guide](TELEGRAPH_API_GUIDE.md)

## Key Features

### News sources
- National University Bangladesh (nu.ac.bd) notices
- Prothom Alo — general + Science & Technology
- BBC Bangla
- Kaler Kantho — Science & Technology
- Ridmik News — technology

### Core
- Multi-source proxies (HTTP / SOCKS4 / SOCKS5; proxybd & proxyscrape)
- Telegraph Instant-View style reading
- Post categorization / tagging, rate limiting, health-check pings
- Error reporting channel
- Cloudflare Worker scheduler (≈ every 30 minutes)

## Tech Stack

**Language:** Python · **Bot:** Telegram (telepot) · **Scraping:** BeautifulSoup / lxml, curl_cffi, requests · **Hosting:** Docker, GitHub Actions, Cloudflare Workers · **Web (optional helpers):** Flask

## Dependencies

Install from `requirements.txt` (highlights):

- `telepot`, `beautifulsoup4` / `bs4`, `lxml`, `curl_cffi`
- `requests` / `requests-toolbelt`, `aiohttp`, `PySocks`
- `Flask`, `python-dotenv`, `tenacity`, `mega.py`

```bash
pip install -r requirements.txt
```

## How to Run Locally

```bash
git clone https://github.com/MS-Jahan/newspaper-bot-tg.git
cd newspaper-bot-tg
pip install -r requirements.txt
```

Configure environment variables:

```env
BOT_TOKEN=your_telegram_bot_token
CHAT_ID=main_channel_id
SCIENCE_CHAT_ID=science_channel_id
NATIONAL_UNIVERSITY_CHAT_ID=nu_channel_id
ERROR_MESSAGE_CHAT_ID=error_channel_id
HC_PING_ID=healthcheck_ping_id
```

Run the scrapers / `main.py` as needed for your deployment, or use Docker / GitHub Actions.

### Automated scheduling (Cloudflare Worker)

```bash
cd cloudflare-worker
./deploy.sh   # Linux/Mac — or deploy.bat on Windows
```

See [cloudflare-worker/README.md](cloudflare-worker/README.md) for secrets and manual setup.

## Project Structure

- `nunotice.py` — NU notices
- `grab_news.py` / `grab_science_news.py` — Prothom Alo
- `grab_bbc_news.py`, `grab_kalerkontho_science_news.py`, `grab_ridmik_science_news.py`
- `helpers.py` — proxies & utilities
- `cloudflare-worker/` — scheduler

## License

[MIT](LICENSE)
