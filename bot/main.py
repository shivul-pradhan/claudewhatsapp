"""
main.py — ClaudeWhatsApp Home Hub
Place at: /Volumes/MyDrive/HomeHub/bot/main.py

Watches a private WhatsApp group via Playwright, understands messages
using Claude AI, and manages household tasks stored in SQLite.

Run:  python3 bot/main.py
Logs: /Volumes/MyDrive/HomeHub/logs/homehub.log
"""

import os
import re
import json
import asyncio
import logging
from pathlib import Path
from dotenv import load_dotenv

# ── Config ────────────────────────────────────────────────────────────────────
ENV_FILE = os.environ.get("ENV_FILE", "/Volumes/MyDrive/HomeHub/config/.env")
load_dotenv(ENV_FILE)

API_KEY       = os.getenv("ANTHROPIC_API_KEY")
GROUP_NAME    = os.getenv("WHATSAPP_GROUP_NAME", "Home Hub")
MEMBER_1      = os.getenv("MEMBER_1_NAME", "Me")
MEMBER_2      = os.getenv("MEMBER_2_NAME", "Wife")
POLL_INTERVAL = int(os.getenv("POLL_INTERVAL", "5"))
BASE_DIR      = Path(os.getenv("BASE_DIR", "/Volumes/MyDrive/HomeHub"))
CLAUDE_MODEL  = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-20250514")
MAX_TOKENS    = int(os.getenv("CLAUDE_MAX_TOKENS", "500"))

LOG_PATH        = BASE_DIR / "logs" / "homehub.log"
BROWSER_PROFILE = str(BASE_DIR / "data" / "browser_profile")

# ── Logging ───────────────────────────────────────────────────────────────────
LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH),
        logging.StreamHandler()
    ]
)
log = logging.getLogger("homehub")

# ── Local modules ─────────────────────────────────────────────────────────────
import sys
sys.path.insert(0, str(Path(__file__).parent))
import db
import checklists as cl

# ── Claude ────────────────────────────────────────────────────────────────────
import anthropic
_client = None

def get_claude():
    global _client
    if _client is None:
        _client = anthropic.Anthropic(api_key=API_KEY)
    return _client


SYSTEM_PROMPT = """You are HomeBot, a warm and practical home assistant for {member1} and {member2}.
You help them manage household tasks, checklists, and home memory via WhatsApp.

Current open tasks:
{tasks}

Available checklists: {checklists}

Respond ONLY with a valid JSON object — no markdown, no explanation, no preamble. Example:
{{
  "action": "ADD_TASK",
  "task_title": "Fix leaky tap in kitchen",
  "task_owner": "{member1}",
  "task_due": "Friday",
  "task_id_or_name": null,
  "checklist_name": null,
  "memory_note": null,
  "memory_category": null,
  "message": "Added: Fix leaky tap in kitchen. Assigned to you."
}}

Actions and when to use them:
- ADD_TASK       — user wants to add something to the task list
- COMPLETE_TASK  — user says something is done or finished
- LIST_TASKS     — user asks what is pending, open, or on the list
- LIST_DONE      — user asks what has been completed recently
- SHOW_CHECKLIST — user asks for a specific checklist (weekly, groceries, etc.)
- ADD_MEMORY     — user mentions a home fact to remember (boiler serviced, paint colour, contractor)
- RECALL_MEMORY  — user asks about something from home history
- REPLY          — general conversation or anything else

Rules:
- Keep the message field warm, brief, and conversational
- Use checkmarks for confirmations, lists for task views
- If unclear which action to take, default to REPLY and ask a short clarifying question
- Always fill unused fields with null
"""


def ask_claude(user_message: str) -> dict:
    tasks = db.list_tasks()
    tasks_str = json.dumps(tasks, indent=2) if tasks else "No open tasks"
    available_cls = cl.list_available()

    prompt = SYSTEM_PROMPT.format(
        member1=MEMBER_1,
        member2=MEMBER_2,
        tasks=tasks_str,
        checklists=", ".join(available_cls) if available_cls else "none yet"
    )

    response = get_claude().messages.create(
        model=CLAUDE_MODEL,
        max_tokens=MAX_TOKENS,
        system=prompt,
        messages=[{"role": "user", "content": user_message}]
    )

    raw = response.content[0].text.strip()
    raw = re.sub(r"^```json|^```|```$", "", raw, flags=re.MULTILINE).strip()

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        log.error(f"Claude returned non-JSON: {raw}")
        return {"action": "REPLY", "message": "Sorry, I had a hiccup. Could you say that again?"}


def handle_action(parsed: dict) -> str:
    action  = parsed.get("action", "REPLY")
    message = parsed.get("message", "OK")

    if action == "ADD_TASK":
        task_id = db.add_task(
            parsed.get("task_title", "Unnamed task"),
            parsed.get("task_owner"),
            parsed.get("task_due")
        )
        message = message.rstrip() + f" (#{task_id})"

    elif action == "COMPLETE_TASK":
        found = db.complete_task(parsed.get("task_id_or_name", ""))
        if not found:
            message = "I could not find that task. Type 'list' to see what is open."

    elif action == "LIST_TASKS":
        tasks = db.list_tasks()
        if tasks:
            lines = ["Open tasks:"]
            for t in tasks:
                owner = f" ({t['owner']})" if t['owner'] else ""
                due   = f" - due {t['due']}" if t['due'] else ""
                lines.append(f"  #{t['id']} {t['title']}{owner}{due}")
            message = "\n".join(lines)
        else:
            message = "No open tasks — all clear!"

    elif action == "LIST_DONE":
        tasks = db.list_tasks(done=True)
        if tasks:
            lines = ["Completed tasks:"]
            for t in tasks:
                lines.append(f"  {t['title']}")
            message = "\n".join(lines)
        else:
            message = "Nothing completed yet."

    elif action == "SHOW_CHECKLIST":
        name      = parsed.get("checklist_name", "")
        checklist = cl.load(name)
        if checklist:
            message = cl.format_for_whatsapp(checklist)
        else:
            message = cl.format_available_list()

    elif action == "ADD_MEMORY":
        note     = parsed.get("memory_note", "")
        category = parsed.get("memory_category", "general")
        if note:
            db.add_memory(note, category)

    elif action == "RECALL_MEMORY":
        query   = parsed.get("task_id_or_name") or parsed.get("task_title") or ""
        results = db.search_memory(query)
        if results:
            lines = [f"Home memory - '{query}':"]
            for r in results:
                lines.append(f"  {r['note']} ({r['recorded_at'][:10]})")
            message = "\n".join(lines)
        else:
            message = f"Nothing stored about '{query}' yet."

    db.log_message("member", "...", message, action)
    return message


# ── WhatsApp Web Automation ───────────────────────────────────────────────────

async def run_bot():
    from playwright.async_api import async_playwright

    log.info("=" * 60)
    log.info("ClaudeWhatsApp Home Hub starting...")
    log.info(f"Group: {GROUP_NAME} | Members: {MEMBER_1}, {MEMBER_2}")
    log.info(f"Poll interval: {POLL_INTERVAL}s | Model: {CLAUDE_MODEL}")
    log.info("=" * 60)

    async with async_playwright() as p:
        browser = await p.chromium.launch_persistent_context(
            user_data_dir=BROWSER_PROFILE,
            headless=False,
            args=["--no-sandbox", "--disable-blink-features=AutomationControlled"]
        )
        page = browser.pages[0] if browser.pages else await browser.new_page()

        await page.goto("https://web.whatsapp.com", wait_until="domcontentloaded")
        log.info("Waiting for WhatsApp Web — scan QR code if prompted...")

        await page.wait_for_selector('div[data-testid="chat-list"]', timeout=120_000)
        log.info("WhatsApp Web loaded")

        await open_chat(page, GROUP_NAME)

        last_seen = ""

        while True:
            try:
                text, sender = await get_latest_message(page)

                if text and text != last_seen and sender != "bot":
                    last_seen = text
                    log.info(f"[{sender}] {text}")

                    parsed = ask_claude(text)
                    reply  = handle_action(parsed)

                    await send_message(page, reply)
                    log.info(f"[HomeBot] {reply[:100]}")

            except Exception as e:
                log.error(f"Loop error: {e}", exc_info=True)
                await asyncio.sleep(10)

            await asyncio.sleep(POLL_INTERVAL)


async def open_chat(page, group_name: str):
    try:
        search_box = page.locator('div[data-testid="chat-list-search"]')
        await search_box.click()
        await search_box.fill(group_name)
        await asyncio.sleep(1.5)
        result = page.locator(f'span[title="{group_name}"]').first
        await result.click()
        log.info(f"Opened chat: {group_name}")
        await asyncio.sleep(1)
    except Exception as e:
        log.error(f"Could not open chat '{group_name}': {e}")
        raise


async def get_latest_message(page) -> tuple:
    try:
        messages = page.locator("div.message-in, div.message-out")
        count = await messages.count()
        if count == 0:
            return None, "unknown"

        last    = messages.nth(count - 1)
        text_el = last.locator("span.selectable-text").last
        text    = (await text_el.inner_text()).strip()

        classes = await last.get_attribute("class") or ""
        sender  = "bot" if "message-out" in classes else "member"

        return text, sender
    except Exception:
        return None, "unknown"


async def send_message(page, text: str):
    try:
        box = page.locator('div[data-testid="conversation-compose-box-input"]')
        await box.click()
        await page.evaluate(
            """(text) => {
                const el = document.querySelector('[data-testid="conversation-compose-box-input"]');
                if (el) {
                    el.focus();
                    document.execCommand('insertText', false, text);
                }
            }""",
            text
        )
        await asyncio.sleep(0.3)
        await page.keyboard.press("Enter")
        await asyncio.sleep(0.5)
    except Exception as e:
        log.error(f"Failed to send message: {e}")


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    if not API_KEY or API_KEY == "sk-ant-your-key-here":
        log.error("ANTHROPIC_API_KEY is not set. Edit config/.env and try again.")
        raise SystemExit(1)

    db.init()
    asyncio.run(run_bot())
