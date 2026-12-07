#!/bin/bash
# 내 맥에서 미리보기: 이 파일을 더블클릭하면 로컬 서버를 켜고 브라우저로 엶.
# 파일을 고쳐 저장하면 1초 안에 화면이 저절로 새로고침됨. 끝낼 땐 이 터미널 창에서 ⌃C.
cd "$(dirname "$0")/../.." || exit 1
(sleep 1; open "http://localhost:8000/imac/") &
python3 -m http.server 8000
