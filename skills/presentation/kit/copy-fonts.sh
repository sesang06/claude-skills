#!/usr/bin/env bash
# 사용: bash copy-fonts.sh <프로젝트 폴더>
# Windows 사용자 글꼴 폴더의 옴니고딕 다섯 굵기를 <프로젝트>/public/fonts 로 복사(원본 유지).
set -e
dest="${1:-.}/public/fonts"; mkdir -p "$dest"
src="$LOCALAPPDATA/Microsoft/Windows/Fonts"
for w in 015 025 035 045 055; do cp "$src/210 옴니고딕 $w.ttf" "$dest/OmniGothic-$w.ttf"; done
ls "$dest"
