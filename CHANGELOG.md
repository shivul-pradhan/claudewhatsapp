# Changelog

All notable changes to ClaudeWhatsApp will be documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

---

## [0.1.0] — 2026-04-16

### Added
- Initial release 🎉
- Playwright-based WhatsApp Web automation (no Business API required)
- Claude AI natural language understanding for task management
- SQLite local database for tasks and message history
- `ADD_TASK`, `COMPLETE_TASK`, `LIST_TASKS`, `LIST_DONE`, `SHOW_CHECKLIST` actions
- Persistent Chromium browser session (scan QR once, stays logged in)
- macOS auto-start via launchd plist
- Three starter checklists: weekly routine, monthly maintenance, groceries
- Custom checklist support via JSON files
- Tailscale-compatible remote access
- Live log output to `logs/homehub.log`
- `setup.sh` one-time Mac installation script
- `CLAUDE.md` project config for Claude Code

---

## [Unreleased]

### Planned
- Telegram bot support
- Checklist item toggling via WhatsApp
- Home memory and history log
- Recurring task schedules
- Linux / Raspberry Pi support
- Web dashboard for task management
- Multi-language support
