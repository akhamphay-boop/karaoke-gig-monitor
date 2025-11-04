# monitor_rss.py
import feedparser, json, os, re, requests

# ======= CONFIG =======
# Add as many feed URLs as you want (Craigslist searches, Google Alerts RSS, etc.)
FEEDS = [
  # Craigslist examples (edit/add regions & categories as you like):
  "https://sfbay.craigslist.org/search/sss?query=karaoke&format=rss",
  "https://sfbay.craigslist.org/search/ggg?query=karaoke&format=rss",  # gigs
  # Add Google Alerts RSS feeds here too (they look like long 'feed?output=rss' URLs)
]

# Keywords to match (case-insensitive)
KEYWORDS = [
  "karaoke", "karaoke night", "karaoke dj", "karaoke host",
  "karaoke emcee", "karaoke kjs", "singing host",
  # broader:
  "bar entertainment", "weekly entertainment", "host karaoke"
]

# Optional extra filtering: only alert if any of these city names appear
REGION_HINTS = [
  # e.g., "San Jose", "Santa Clara", "Campbell", "Willow Glen"
]

# Slack Incoming Webhook (set as a GitHub secret, not here)
SLACK_WEBHOOK = os.environ.get("SLACK_WEBHOOK")

# Store seen IDs to avoid duplicate alerts
SEEN_FILE = "seen.json"
# ======= END CONFIG =======

def load_seen():
    try:
        with open(SEEN_FILE) as f:
            return set(json.load(f))
    except Exception:
        return set()

def save_seen(seen):
    with open(SEEN_FILE, "w") as f:
        json.dump(sorted(list(seen)), f)

def matches(entry):
    text = (entry.get("title","") + " " + entry.get("summary","")).lower()
    if KEYWORDS and not any(k.lower() in text for k in KEYWORDS):
        return False
    if REGION_HINTS:
        region_text = (entry.get("title","") + " " + entry.get("summary","")).lower()
        if not any(r.lower() in region_text for r in REGION_HINTS):
            return False
    return True

def strip_html(s):
    return re.sub(r"<[^>]+>", "", s or "").strip()

def alert_slack(entry):
    if not SLACK_WEBHOOK:
        print("No SLACK_WEBHOOK set; printing instead:")
        print(entry.get("title"), entry.get("link"))
        return
    title = entry.get("title", "New match")
    link = entry.get("link", "")
    summary = strip_html(entry.get("summary", ""))
    payload = {
        "text": f"*New karaoke lead:* {title}\n{summary}\n{link}"
    }
    try:
        r = requests.post(SLACK_WEBHOOK, json=payload, timeout=12)
        r.raise_for_status()
    except Exception as e:
        print("Slack error:", e)

def run():
    seen = load_seen()
    any_new = False
    for url in FEEDS:
        try:
            feed = feedparser.parse(url)
        except Exception as e:
            print("Feed error:", url, e)
            continue
        for e in feed.entries:
            uid = e.get("id") or e.get("link")
            if not uid or uid in seen:
                continue
            if matches(e):
                alert_slack(e)
                any_new = True
            seen.add(uid)
    save_seen(seen)
    print("Done.", "New alerts sent." if any_new else "No new matches.")

if __name__ == "__main__":
    run()
