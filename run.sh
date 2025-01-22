#!/bin/bash
LD_LIBRARY_PATH="$PYTHON_LD_LIBRARY_PATH"

/home/runner/${REPL_SLUG}/venv/bin/python main.py &
while true; do
  status_code=$(curl -s -o /dev/null -w "%{http_code}" https://discord.com/api/v9/)
  if [ $status_code -eq 429 ]; then
    kill 1
  fi
  sleep $(shuf -i 300-600 -n 1)
done
#(cd discord-irc && npm start -- --config ~/DelightfulPristineWatchdog/config.json && cd -)