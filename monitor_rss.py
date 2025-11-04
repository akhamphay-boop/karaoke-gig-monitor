# monitor_rss.py
import feedparser, json, os, re, smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# ======= CONFIG =======
# Feeds for San Jose / South Bay (modify anytime)
FEEDS = [
  "https://sfbay.craigslist.org/search/ggg?query=karaoke&format=rss",
  "https://sfbay.craigslist.org/search/sss?query=karaoke&format=rss",
]

# Keywords and optional region hints
KEYWORDS = [
  "karaoke", "karaoke night", "karaoke dj", "karaoke host",
  "karaoke emcee", "kj", "emcee", "host needed", "weekly entertainment"
]
REGION_HINTS = ["san jose", "santa clara", "campbell", "los gatos", "milpitas", "willow glen", "cupertino"]

SEEN_FILE = "seen.json"

# Email settings (set via GitHub Secrets — do NOT hardcode here)
SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_USER = os.environ.get("GMAIL_USER")         # e.g. akhamphay@gmail.com
SMTP_PASS = os.environ.get("GMAIL_APP_PASSWORD") # 16-char app password
TO_EMAIL  = os.environ.get("TO_EMAIL")           # where to send alerts
FROM_NAME = "Karaoke Gig Monitor"
SUBJECT_PREFIX = "🎤 New karaoke lead"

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
    if REGION_HINTS and not any(r.lower() in text for r in REGION_HINTS):
        # Allow if region not specified in text, but title clearly contains karaoke
        # You can tighten this by returning False here instead
        pass
    return True

def strip_html(s):
    return re.sub(r"<[^>]+>", "", s or "").strip()

def send_email_alert(entry):
    if not (SMTP_USER and SMTP_PASS and TO_EMAIL):
        print("Email not configured (missing GMAIL_USER / GMAIL_APP_PASSWORD / TO_EMAIL).")
        return

    title = entry.get("title", "New match")
    link = entry.get("link", "")
    summary = strip_html(entry.get("summary", ""))

    body = f"""<p><b>{title}</b></p>
<p>{summary}</p>
<p><a href="{link}">{link}</a></p>
<p style="color:#888">Source feed item matched by Karaoke Gig Monitor.</p>
"""
    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"{SUBJECT_PREFIX}: {title}"
    msg["From"] = f"{FROM_NAME} <{SMTP_USER}>"
    msg["To"] = TO_EMAIL
    msg.attach(MIMEText(body, "html"))

    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
        server.starttls()
        server.login(SMTP_USER, SMTP_PASS)
        server.send_message(msg)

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
                send_email_alert(e)
                any_new = True
            seen.add(uid)
    save_seen(seen)
    print("Done.", "New alerts sent." if any_new else "No new matches.")

if __name__ == "__main__":
    run()
