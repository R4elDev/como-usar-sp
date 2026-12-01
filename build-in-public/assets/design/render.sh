#!/bin/bash
# uso: render.sh arquivo.html saida.png
D="$(cd "$(dirname "$0")" && pwd)"
"/c/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --disable-gpu --virtual-time-budget=5000 --screenshot="$(cygpath -w "$(realpath "$2")")" --window-size=1080,1350 --hide-scrollbars "file:///$(cygpath -m "$D/$1")" 2>&1 | grep -v ERROR
