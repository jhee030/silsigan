#!/bin/bash
# 실·시간 아이맥 시작: 잠자기 막고 → 크롬을 전체화면(키오스크)으로 열기
# 크롬이 없으면 사파리로 열림 (사파리는 열린 뒤 ⌃⌘F로 전체화면)
URL="https://jhee030.github.io/silsigan/imac/"

pkill -x caffeinate 2>/dev/null
nohup caffeinate -dimsu >/dev/null 2>&1 &   # 화면·컴퓨터 잠자기 막기 (터미널 창을 닫아도 계속)
disown

if [ -d "/Applications/Google Chrome.app" ]; then
  osascript -e 'quit app "Google Chrome"' 2>/dev/null
  sleep 2
  open -na "Google Chrome" --args --kiosk --noerrdialogs --disable-session-crashed-bubble \
    --disable-features=Translate --autoplay-policy=no-user-gesture-required \
    --overscroll-history-navigation=0 "$URL"
else
  open -a Safari "$URL"
fi
