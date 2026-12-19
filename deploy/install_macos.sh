#!/usr/bin/env bash
set -euo pipefail

ROOT="/path/to/ww-reel-machine"
PY="/Library/Frameworks/Python.framework/Versions/3.14/bin/python3"
LA="$HOME/Library/LaunchAgents"
LOGDIR="$HOME/Library/Logs"
mkdir -p "$LA" "$LOGDIR" "$ROOT/logs"

cat > "$LA/com.webwizard.reel-listener.plist" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.webwizard.reel-listener</string>
  <key>ProgramArguments</key><array>
    <string>/bin/bash</string>
    <string>-c</string>
    <string>cd "$ROOT" &amp;&amp; exec "$PY" reel.py listen</string>
  </array>
  <key>EnvironmentVariables</key><dict>
    <key>PATH</key><string>/opt/homebrew/bin:/usr/local/bin:/Library/Frameworks/Python.framework/Versions/3.14/bin:/usr/bin:/bin:/usr/sbin:/sbin</string>
    <key>PYTHONUNBUFFERED</key><string>1</string>
  </dict>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>ThrottleInterval</key><integer>10</integer>
  <key>StandardOutPath</key><string>$LOGDIR/ww-reel-listener.log</string>
  <key>StandardErrorPath</key><string>$LOGDIR/ww-reel-listener.err.log</string>
</dict></plist>
EOF

launchctl unload "$LA/com.webwizard.reel-listener.plist" 2>/dev/null || true
launchctl load "$LA/com.webwizard.reel-listener.plist"
crontab "$ROOT/crontab.txt"
echo "Installed LaunchAgent com.webwizard.reel-listener and daily 04:00 crontab."
