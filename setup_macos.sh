#!/bin/bash
#
# setup_macos.sh — one-shot installer for macOS
#
#   ./setup_macos.sh            install venv + deps, register daily run at 09:00
#   ./setup_macos.sh --time 07:30   custom time
#   ./setup_macos.sh --no-schedule   only venv + deps
#   ./setup_macos.sh --uninstall     remove the launchd agent
#
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LABEL="com.garrysun.weather"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
LOG_DIR="$HOME/Library/Logs/weather-forecast-dymer"
RUN_TIME="09:00"
SCHEDULE=1

while [[ $# -gt 0 ]]; do
  case "$1" in
    --time) RUN_TIME="$2"; shift 2 ;;
    --no-schedule) SCHEDULE=0; shift ;;
    --uninstall)
      launchctl unload "$PLIST" 2>/dev/null || true
      rm -f "$PLIST"
      echo "🗑  Автозапуск видалено ($LABEL)"
      exit 0 ;;
    -h|--help) sed -n '2,10p' "$0"; exit 0 ;;
    *) echo "Невідомий аргумент: $1" >&2; exit 1 ;;
  esac
done

echo "📂 Репозиторій: $REPO_DIR"

# --- 1. Python -------------------------------------------------------------
if ! command -v python3 >/dev/null 2>&1; then
  echo "❌ python3 не знайдено. Встанови: brew install python@3.12  (або xcode-select --install)" >&2
  exit 1
fi
echo "🐍 $(python3 --version)"

# --- 2. venv + deps --------------------------------------------------------
cd "$REPO_DIR"
if [[ ! -d .venv ]]; then
  echo "📦 Створюю virtualenv..."
  python3 -m venv .venv
fi
./.venv/bin/python -m pip install --upgrade pip --quiet
./.venv/bin/python -m pip install -r requirements.txt --quiet
echo "✅ Залежності встановлено"

# --- 3. .env ---------------------------------------------------------------
if [[ ! -f .env ]]; then
  cp .env.example .env
  echo "📝 Створено .env — впиши NOTION_API_KEY, якщо потрібна інтеграція з Notion"
fi

# --- 4. smoke test ---------------------------------------------------------
echo "🚦 Тестовий запуск..."
if ./.venv/bin/python weather_forecast.py >/tmp/weather_test.log 2>&1; then
  echo "✅ Скрипт працює"
else
  echo "⚠️  Скрипт завершився з помилкою — дивись /tmp/weather_test.log" >&2
fi

# --- 5. launchd ------------------------------------------------------------
if [[ "$SCHEDULE" -eq 1 ]]; then
  HOUR="${RUN_TIME%%:*}"
  MINUTE="${RUN_TIME##*:}"
  HOUR=$((10#$HOUR)); MINUTE=$((10#$MINUTE))

  mkdir -p "$LOG_DIR" "$HOME/Library/LaunchAgents"

  cat > "$PLIST" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key>
  <array>
    <string>$REPO_DIR/.venv/bin/python</string>
    <string>$REPO_DIR/weather_forecast.py</string>
  </array>
  <key>WorkingDirectory</key><string>$REPO_DIR</string>
  <key>StartCalendarInterval</key>
  <dict>
    <key>Hour</key><integer>$HOUR</integer>
    <key>Minute</key><integer>$MINUTE</integer>
  </dict>
  <key>RunAtLoad</key><false/>
  <key>StandardOutPath</key><string>$LOG_DIR/weather.log</string>
  <key>StandardErrorPath</key><string>$LOG_DIR/weather.err</string>
  <key>EnvironmentVariables</key>
  <dict><key>LANG</key><string>uk_UA.UTF-8</string></dict>
</dict>
</plist>
PLIST

  launchctl unload "$PLIST" 2>/dev/null || true
  launchctl load "$PLIST"
  echo "⏰ Автозапуск щодня о $(printf '%02d:%02d' "$HOUR" "$MINUTE") зареєстровано"
  echo "   Логи: $LOG_DIR/weather.log"
fi

cat <<EOF

Готово. Корисні команди:

  запуск вручну      $REPO_DIR/.venv/bin/python $REPO_DIR/weather_forecast.py
  статус автозапуску launchctl list | grep weather
  форс-запуск        launchctl start $LABEL
  логи               tail -20 $LOG_DIR/weather.log
  видалити           $REPO_DIR/setup_macos.sh --uninstall
EOF
