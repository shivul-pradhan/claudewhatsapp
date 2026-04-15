# 🏠 ClaudeWhatsApp

> An AI-powered home assistant that lives in your WhatsApp group chat.  
> Tasks, checklists, reminders, and home memory — for you and your household.

**Self-hosted. Private. No WhatsApp Business API needed.**

---

## What is this?

ClaudeWhatsApp is an open source home management bot that runs quietly on your Mac (or any always-on machine). It watches a private WhatsApp group, understands natural language messages using Claude AI, and manages your household tasks and checklists — all stored locally in a SQLite database on your own hardware.

No new apps. No subscriptions. No data leaving your home except the message text sent to the Claude API.

```
You (WhatsApp):  "add task fix the leaky tap, remind us Friday"
HomeBot:         "✓ Added. I'll remind both of you Friday morning."

Wife (WhatsApp): "show groceries"
HomeBot:         "📋 Groceries — 4 items left:
                  ⬜ Milk  ⬜ Eggs  ⬜ Olive oil  ⬜ Bread"
```

---

## Features

- **Natural language** — no commands to memorise, just talk to it
- **Shared tasks** — both partners see and update the same list
- **Custom checklists** — weekly routine, groceries, maintenance, anything you define
- **Home memory** — logs your home's history (appliances, contractors, repairs)
- **Proactive reminders** — nudges you before things become problems
- **Fully local** — all data stored in SQLite on your own machine
- **Auto-start** — runs on Mac login via launchd, survives reboots
- **Remote access** — works with Tailscale so you can add tasks from anywhere

---

## How it works

```
Your WhatsApp group
      │
      ▼
Playwright (controls WhatsApp Web in Chromium on your Mac)
      │
      ▼
Claude AI (understands intent, decides action)
      │
      ▼
SQLite DB (stores tasks, checklists, home history)
      │
      ▼
Reply typed back into WhatsApp Web
```

The bot polls your WhatsApp group every few seconds, picks up new messages, sends them to Claude with your current task context, and types the response back — all without any WhatsApp API account.

---

## Requirements

- **macOS** (tested on macOS 13+; Linux should work too)
- **Python 3.9+**
- **An Anthropic API key** — get one at [console.anthropic.com](https://console.anthropic.com)
- **A WhatsApp account** for the bot (a spare SIM or your own number)
- **A private WhatsApp group** with you, your household members, and the bot number

---

## Installation

### 1. Clone the repo

```bash
git clone https://github.com/yourusername/claudewhatsapp.git
cd claudewhatsapp
```

### 2. Install dependencies

```bash
pip3 install playwright anthropic python-dotenv
python3 -m playwright install chromium
```

### 3. Configure your environment

Copy the example config and fill in your details:

```bash
cp config/.env.example config/.env
nano config/.env
```

```env
# Your Anthropic API key
ANTHROPIC_API_KEY=sk-ant-...

# The exact name of your WhatsApp group
WHATSAPP_GROUP_NAME=Home Hub

# Names of household members (used by Claude to personalise responses)
MEMBER_1_NAME=Me
MEMBER_2_NAME=Wife

# How often to check for new messages (seconds)
POLL_INTERVAL=5
```

### 4. Run it for the first time

```bash
python3 bot/main.py
```

A Chromium window will open with WhatsApp Web. **Scan the QR code** with your WhatsApp. The session is saved to `data/browser_profile/` — you only need to do this once.

### 5. Enable auto-start on Mac login

Once QR scanning works, run the setup script to register the launchd agent:

```bash
bash setup.sh
launchctl load ~/Library/LaunchAgents/com.homehub.whatsapp.plist
```

The bot will now start automatically whenever your Mac is on.

---

## Project structure

```
claudewhatsapp/
├── bot/
│   └── main.py                  ← Main bot logic
├── checklists/
│   ├── weekly_routine.json      ← Starter weekly checklist
│   ├── monthly_maintenance.json ← Monthly home maintenance
│   └── groceries.json           ← Grocery essentials template
├── config/
│   ├── .env                     ← Your config (never commit this)
│   └── .env.example             ← Template
├── data/
│   ├── tasks.db                 ← SQLite database (auto-created)
│   └── browser_profile/         ← Playwright Chrome session (auto-created)
├── logs/
│   ├── homehub.log
│   └── homehub_error.log
├── setup.sh                     ← One-time Mac setup script
├── CLAUDE.md                    ← Claude Code project config
└── README.md
```

---

## Usage — just talk to it

ClaudeWhatsApp understands natural language. You don't need to remember any syntax.

| Say something like… | What happens |
|---|---|
| `"add task fix the garden gate"` | Task added to the database |
| `"done fix the garden gate"` | Task marked complete |
| `"what's on the list?"` / `"list tasks"` | Shows all open tasks |
| `"what did we finish this week?"` | Shows completed tasks |
| `"show the weekly routine"` | Displays your weekly checklist |
| `"show groceries"` | Displays your grocery checklist |
| `"remind us to call the plumber on Friday"` | Adds a task with a due date |
| `"who's doing what?"` | Summary of tasks by owner |

---

## Adding your own checklists

Create a `.json` file in the `checklists/` folder:

```json
{
  "title": "Before Holiday",
  "items": [
    { "label": "Lock all windows", "done": false },
    { "label": "Unplug appliances", "done": false },
    { "label": "Set alarm", "done": false },
    { "label": "Water the plants", "done": false },
    { "label": "Hold mail delivery", "done": false }
  ]
}
```

Then say in WhatsApp: `"show before holiday checklist"` — Claude finds it automatically.

---

## Remote access with Tailscale

If you have [Tailscale](https://tailscale.com) installed on your Mac, the bot is reachable from anywhere on your Tailscale network:

```bash
# SSH into your Mac from anywhere
ssh your-mac.tail1234.ts.net

# Watch live logs
tail -f ~/path/to/claudewhatsapp/logs/homehub.log

# Restart the bot
launchctl unload ~/Library/LaunchAgents/com.homehub.whatsapp.plist
launchctl load  ~/Library/LaunchAgents/com.homehub.whatsapp.plist
```

---

## Managing the bot

```bash
# Start
launchctl load ~/Library/LaunchAgents/com.homehub.whatsapp.plist

# Stop
launchctl unload ~/Library/LaunchAgents/com.homehub.whatsapp.plist

# Watch logs live
tail -f logs/homehub.log

# Run manually (useful for debugging)
python3 bot/main.py
```

---

## Privacy & data

- All task and checklist data is stored **locally** in `data/tasks.db` — a SQLite file on your own machine
- The only data that leaves your network is the **text of WhatsApp messages**, sent to the Anthropic API to determine intent
- No message history is stored by this project beyond your local SQLite log
- The browser session (WhatsApp login) is stored locally in `data/browser_profile/`
- **Never commit your `config/.env` file** — it contains your API key

---

## ⚠️ Important notices

**WhatsApp automation:** This project uses Playwright to automate WhatsApp Web on a personal account. This is intended for **personal, private household use only**. WhatsApp's Terms of Service restrict automation on personal accounts — use this at your own discretion. For commercial use, consider the [WhatsApp Business API](https://developers.facebook.com/docs/whatsapp).

**Anthropic / Meta trademarks:** This is an independent open source project. It is **not affiliated with, endorsed by, or connected to Anthropic or Meta** in any way. "Claude" is a trademark of Anthropic. "WhatsApp" is a trademark of Meta.

---

## Roadmap

- [ ] Telegram bot support (fully open API, great alternative)
- [ ] Checklist item completion via WhatsApp (tick individual items)
- [ ] Home memory / history log ("when did we last service the boiler?")
- [ ] Recurring task schedules
- [ ] Multi-language support
- [ ] Linux / Raspberry Pi support
- [ ] Web dashboard to view tasks without WhatsApp

---

## Contributing

Contributions are very welcome. This started as a personal home project and there's a lot of room to grow.

1. Fork the repo
2. Create a feature branch: `git checkout -b feature/my-idea`
3. Commit your changes: `git commit -m 'Add my idea'`
4. Push and open a Pull Request

Please open an issue first for larger changes so we can discuss direction.

---

## License

MIT License — free to use, modify, and distribute. See [LICENSE](LICENSE) for details.

---

<p align="center">
  Built with ♥ for home use · <a href="https://claudewhatsapp.com">claudewhatsapp.com</a>
</p>
