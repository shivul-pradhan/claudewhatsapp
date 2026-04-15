#!/bin/bash
# ============================================================
# Claude WhatsApp Home Hub — Mac Setup Script
# Run once: bash /Volumes/MyDrive/HomeHub/setup.sh
# ============================================================

BASE="/Volumes/MyDrive/HomeHub"

echo ""
echo "🏠 Setting up Claude WhatsApp Home Hub on your SSD..."
echo ""

# 1. Create folder structure
mkdir -p "$BASE/bot"
mkdir -p "$BASE/data"
mkdir -p "$BASE/logs"
mkdir -p "$BASE/checklists"
mkdir -p "$BASE/config"

echo "✅ Folder structure created at $BASE"

# 2. Create .env file (user fills in their key)
if [ ! -f "$BASE/config/.env" ]; then
cat > "$BASE/config/.env" << 'EOF'
# Anthropic API Key — get from console.anthropic.com
ANTHROPIC_API_KEY=your_key_here

# WhatsApp group name exactly as it appears in WhatsApp Web
WHATSAPP_GROUP_NAME=Home Hub

# Your names (used by Claude to personalize responses)
MEMBER_1_NAME=Me
MEMBER_2_NAME=Wife

# How often to poll WhatsApp Web for new messages (seconds)
POLL_INTERVAL=5
EOF
echo "✅ Config file created → fill in your API key at: $BASE/config/.env"
else
echo "ℹ️  Config already exists, skipping."
fi

# 3. Check Python 3
if ! command -v python3 &>/dev/null; then
  echo "❌ Python 3 not found. Install from: https://brew.sh then: brew install python"
  exit 1
fi
echo "✅ Python 3 found: $(python3 --version)"

# 4. Check/install pip packages
echo ""
echo "📦 Installing Python dependencies..."
pip3 install playwright anthropic python-dotenv --quiet
python3 -m playwright install chromium
echo "✅ Dependencies installed"

# 5. Create the launchd plist for auto-start
PLIST_PATH="$HOME/Library/LaunchAgents/com.homehub.whatsapp.plist"
cat > "$PLIST_PATH" << EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN"
  "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>com.homehub.whatsapp</string>
  <key>ProgramArguments</key>
  <array>
    <string>/usr/bin/python3</string>
    <string>$BASE/bot/main.py</string>
  </array>
  <key>RunAtLoad</key>
  <true/>
  <key>KeepAlive</key>
  <true/>
  <key>StandardOutPath</key>
  <string>$BASE/logs/homehub.log</string>
  <key>StandardErrorPath</key>
  <string>$BASE/logs/homehub_error.log</string>
  <key>EnvironmentVariables</key>
  <dict>
    <key>ENV_FILE</key>
    <string>$BASE/config/.env</string>
  </dict>
</dict>
</plist>
EOF

echo "✅ Auto-start agent created"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  NEXT STEPS:"
echo ""
echo "  1. Add your Anthropic API key:"
echo "     nano $BASE/config/.env"
echo ""
echo "  2. Run the bot manually first to scan WhatsApp QR:"
echo "     python3 $BASE/bot/main.py"
echo ""
echo "  3. After QR scan works, enable auto-start:"
echo "     launchctl load $PLIST_PATH"
echo ""
echo "  4. Connect via Tailscale from anywhere ✈️"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
