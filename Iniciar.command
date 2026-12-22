#!/bin/zsh
cd "${0:A:h}"
if /usr/bin/curl -fsS http://127.0.0.1:5164/ 2>/dev/null | /usr/bin/grep -q 'NEXO Console'; then
  open http://127.0.0.1:5164/
  exit 0
fi
(sleep 2; open http://127.0.0.1:5164/) &
python3 server.py
