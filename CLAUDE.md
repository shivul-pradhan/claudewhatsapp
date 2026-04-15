# HomeHub — Claude Code Project

## What this is
A private WhatsApp Web automation bot for home task and checklist management.
Runs on a Mac using Playwright to control WhatsApp Web, with Claude AI as the brain.

## Project layout (on SSD)
```
/Volumes/MyDrive/HomeHub/
├── bot/
│   └── main.py          ← Main bot (Playwright + Claude + SQLite)
├── checklists/
│   ├── weekly_routine.json
│   ├── monthly_maintenance.json
│   └── groceries.json
├── config/
│   └── .env             ← API key + settings (never commit this)
├── data/
│   ├── tasks.db         ← SQLite task database
│   └── browser_profile/ ← Playwright persistent Chrome session (WhatsApp login)
└── logs/
    ├── homehub.log
    └── homehub_error.log
```

## How to run
```bash
# First time / manual run
python3 /Volumes/MyDrive/HomeHub/bot/main.py

# Enable auto-start (after first QR scan)
launchctl load ~/Library/LaunchAgents/com.homehub.whatsapp.plist

# Stop auto-start
launchctl unload ~/Library/LaunchAgents/com.homehub.whatsapp.plist

# Watch logs live
tail -f /Volumes/MyDrive/HomeHub/logs/homehub.log
```

## Key dependencies
- `playwright` — controls WhatsApp Web in Chromium
- `anthropic` — Claude API for natural language understanding
- `python-dotenv` — loads config from .env
- `sqlite3` — built into Python, no install needed

## Adding new checklists
Create a new `.json` file in `/Volumes/MyDrive/HomeHub/checklists/` following this format:
```json
{
  "title": "My Checklist",
  "items": [
    { "label": "Item one", "done": false },
    { "label": "Item two", "done": false }
  ]
}
```
Then say in WhatsApp: *"show checklist my checklist"*

## WhatsApp commands (natural language — no syntax needed)
| Say something like...              | What happens                        |
|------------------------------------|-------------------------------------|
| "add task fix the gate"            | Task added to DB                    |
| "done fix the gate"                | Task marked complete                |
| "list tasks" / "what's pending?"   | Shows all open tasks                |
| "show weekly routine"              | Displays weekly checklist           |
| "show groceries"                   | Displays grocery list               |
| "what did we finish this week?"    | Lists completed tasks               |

## Environment variables (.env)
```
ANTHROPIC_API_KEY=sk-ant-...
WHATSAPP_GROUP_NAME=Home Hub
MEMBER_1_NAME=Me
MEMBER_2_NAME=Wife
POLL_INTERVAL=5
```

## Tailscale access
The Mac runs this bot 24/7. With Tailscale installed, you can SSH into the Mac
from anywhere and check logs or restart the bot:
```bash
ssh your-mac.tail1234.ts.net
tail -f /Volumes/MyDrive/HomeHub/logs/homehub.log
```

## Notes
- The `data/browser_profile/` folder stores the WhatsApp Web session.
  Once you've scanned the QR code once, it stays logged in across restarts.
- The bot only reads the LAST message in the chat to avoid re-processing history.
- All task data stays 100% local on your SSD — nothing leaves your home network
  except the Claude API call (message text only).
