# Karaoke Gig Monitor — Email Alert Setup (San Jose / South Bay)

This guide walks you through setting up a **free** GitHub Actions job that checks Craigslist RSS feeds for **karaoke** gigs in **San Jose / South Bay** and sends **email alerts** to you.

![GitHub repo home](images/step0_repo_home.png)

---

## What you'll create
- `monitor_rss.py` — Python script that reads Craigslist RSS, filters by keywords, and emails matches.
- `.github/workflows/schedule.yml` — runs the script **every hour** for free on GitHub Actions.
- `seen.json` — remembers what you've already seen so you don't get duplicates.

## Prereqs
- A GitHub account and a **public repo**.
- A Gmail account (e.g., **akhamphay@gmail.com**) and a **Gmail App Password** (16-digit code).

### Create a Gmail App Password
1. Go to **Google Account → Security → 2‑Step Verification** and ensure it's enabled.
2. In the **App passwords** section, create a new password (choose *Mail* / *Other* → "karaoke monitor").
3. Copy the **16‑character** password — you'll paste it into GitHub **Secrets** next.

---

## 1) Add files to your repo
In GitHub repo → **Add file → Create new file**:

1. **`monitor_rss.py`** — paste the contents from this repo file.
2. **`requirements.txt`** *(exactly)*:
   ```
   feedparser==6.0.11
   ```
3. **`seen.json`** with just:
   ```
   []
   ```
4. **`.github/workflows/schedule.yml`** — paste the workflow from this repo file.

> Tip: If the `.github/...` path doesn't exist, just type it in the filename box and GitHub will create it.

---

## 2) Add GitHub Secrets (for email)
Repo **Settings → Secrets and variables → Actions → New repository secret**:

- **GMAIL_USER** = `akhamphay@gmail.com`
- **GMAIL_APP_PASSWORD** = *(your 16‑digit App Password)*
- **TO_EMAIL** = `akhamphay@gmail.com`  *(or any destination email)*

---

## 3) Test a run
- Go to the **Actions** tab → select **hourly-rss-monitor** → **Run workflow**.
- Open the job logs to verify. If a match is found, you’ll get an email. Otherwise log says "No new matches."

---

## 4) Customize
- Edit `FEEDS` in `monitor_rss.py` to add/remove Craigslist regions or Google Alerts RSS.
- Tweak `KEYWORDS` and `REGION_HINTS` to reduce noise.
- Change the schedule in `.github/workflows/schedule.yml` by editing the cron line.

---

## Feeds included by default
- `https://sfbay.craigslist.org/search/ggg?query=karaoke&format=rss`
- `https://sfbay.craigslist.org/search/sss?query=karaoke&format=rss`

Add more as needed (e.g., Sacramento): `https://sacramento.craigslist.org/search/ggg?query=karaoke&format=rss`

---

## Troubleshooting
- **No emails?**
  - Check **Actions logs** for errors.
  - Ensure all **Secrets** are set.
  - App Password must be 16 characters and 2‑Step Verification must be ON.
- **Duplicates?** Confirm `seen.json` is being updated/committed by the workflow.
- **Too many irrelevant hits?** Tighten `KEYWORDS` and set `REGION_HINTS` strictly.

---

**You’re set!** It will run hourly and email you when a new karaoke lead appears.
