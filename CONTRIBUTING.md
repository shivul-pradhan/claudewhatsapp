# Contributing to ClaudeWhatsApp

Thank you for your interest in contributing! This project started as a personal home tool and is growing into something others can use too. All contributions are welcome — whether that's bug fixes, new features, documentation, or just sharing how you're using it.

---

## Getting started

1. **Fork** the repository on GitHub
2. **Clone** your fork locally:
   ```bash
   git clone https://github.com/your-username/claudewhatsapp.git
   cd claudewhatsapp
   ```
3. **Set up** your environment:
   ```bash
   pip3 install playwright anthropic python-dotenv
   python3 -m playwright install chromium
   cp config/.env.example config/.env
   # Fill in your API key and settings
   ```
4. **Create a branch** for your change:
   ```bash
   git checkout -b feature/your-feature-name
   ```

---

## What to work on

Check the [Roadmap in the README](README.md#roadmap) for planned features. Issues labelled `good first issue` are a great starting point.

**Most wanted contributions right now:**

- **Telegram support** — a parallel bot implementation using the Telegram Bot API (fully open, no automation needed)
- **Checklist item toggling** — let users tick off individual checklist items via WhatsApp
- **Home memory / history** — log events like "boiler serviced 12 April 2026" and let Claude answer questions about them
- **Recurring tasks** — "every Monday remind us to take out the bins"
- **Linux / Raspberry Pi support** — test and document running this on a Pi as a low-power always-on server
- **Web dashboard** — a simple local web UI to view and manage tasks without WhatsApp

---

## Guidelines

### Code style
- Python: follow PEP 8, use descriptive variable names, add comments for non-obvious logic
- Keep functions small and single-purpose
- Log important actions using the existing `log` logger, not `print()`

### Commits
Write clear commit messages in the imperative: `Add Telegram bot support`, not `Added telegram` or `telegram stuff`.

### Pull requests
- One feature or fix per PR
- Include a short description of what changed and why
- If it's a new feature, update the README accordingly
- For anything significant, open an issue first so we can discuss before you spend time building

### What not to do
- Don't commit `config/.env` or any file containing API keys
- Don't commit `data/browser_profile/` or `data/tasks.db`
- Don't add dependencies without a good reason — keep the install simple

---

## Adding a new checklist template

The easiest contribution — just add a `.json` file to `checklists/`:

```json
{
  "title": "Spring Cleaning",
  "items": [
    { "label": "Wash all windows", "done": false },
    { "label": "Clean behind appliances", "done": false },
    { "label": "Sort and donate unused items", "done": false }
  ]
}
```

Name it clearly (e.g. `spring_cleaning.json`) and open a PR. We'll collect a library of useful household templates.

---

## Reporting bugs

Open a GitHub issue with:
- What you did
- What you expected to happen
- What actually happened
- Your OS and Python version
- Relevant log output from `logs/homehub.log` (remove any personal info first)

---

## Questions?

Open a GitHub Discussion or an issue tagged `question`. There are no stupid questions — this project sits at an unusual intersection of AI, browser automation, and home life, and we're all figuring it out together.
