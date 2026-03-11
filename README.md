text
# X Follower Cleaner

Ever looked at your follower list and thought *"who are half these people?"* — This tool goes through your followers, checks if you follow them back, and quietly removes the ones you don't. No API key, no paid subscriptions, just Python and your browser.

---

## What it does

It logs into your X account using your browser cookies, pulls your following list, then goes through your followers one by one. If you don't follow someone back, it removes them. If you do, it leaves them alone. Simple.

---

## What you need

- Python 3.8 or higher
- Google Chrome
- The [Cookie Editor](https://chromewebstore.google.com/detail/cookie-editor/hlkenndednhfkekhgcdicdfddnkalmdm) Chrome extension (free)

---

## Getting started

**Clone and install:**
```bash
git clone https://github.com/anaa-2562/x-follower-cleaner.git
cd x-follower-cleaner
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
Add your username:

bash
copy .env.example .env
Open .env and set your username:

text
TWITTER_USERNAME=your_username_here
Before every run — export your cookies
This is the only "manual" step. It takes about 30 seconds:

Open Chrome and make sure you're logged into x.com

Click the Cookie Editor extension

Type x.com in the filter box

Hit Export and copy everything

Paste it into a file called x_cookies.json in the project folder

Why every time? X detects old/reused automated sessions pretty quickly. Fresh cookies = looks like a real browser visit.

Run it
bash
python followers.py
You'll see it working in real time:

text
[10:32:30] ✅ Logged in
[10:32:37] 📋 Loading who you follow...
[10:32:45] ✅ You follow 43 accounts
[10:32:46] 🔍 Going through your followers...
[10:32:50]   👤 Found @someone
[10:32:51]   🗑️ You don't follow them back — removing
[10:32:55]   ✅ Removed @someone (1 so far)
[10:33:10] 🎉 All done! Removed 5, kept 12 mutuals
A few things to keep in mind
Don't commit x_cookies.json or .env — they're in .gitignore already but worth double checking

If X pops up a verification screen mid-run, just solve it manually in the browser — the script will pick back up

The script has built-in delays between actions so it doesn't look like a bot frantically clicking

Something broke?
What's happening	What to try
ModuleNotFoundError	pip install -r requirements.txt
Script says "login failed"	Re-export fresh cookies and try again
Removed 0 followers	Cookies probably expired — fresh export fixes it
Chrome won't open	Make sure Chrome is actually installed
Got a CAPTCHA	Solve it in the browser window, script continues after
Project layout
text
x-follower-cleaner/
├── followers.py        ← the actual script
├── requirements.txt    ← pip dependencies
├── .env.example        ← copy this to .env and fill in your username
├── .gitignore          ← keeps your cookies and credentials out of git
└── README.md           ← you're reading it
Want to contribute?
X changes their frontend fairly often which can break the selectors. If something stops working and you figure out a fix, a pull request would be very welcome.

Disclaimer
Built for personal use. Be sensible with it — don't run it on accounts you don't own, and use it in a way that's consistent with X's Terms of Service. The usual stuff.

text

***

Save as `README.md` then push:

```bash
git add README.md
git commit -m "add readme"
git push
