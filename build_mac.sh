#!/bin/bash
# 桌面小猫 跨平台版 —— macOS 打包脚本
# 用法: bash build_mac.sh
set -e
cd "$(dirname "$0")"

echo "==> 检查依赖"
python3 -m pip install --quiet -r requirements.txt

echo "==> 清理旧构建"
rm -rf build dist

echo "==> 使用 PyInstaller 打包为 .app"
python3 -m PyInstaller --noconfirm --clean \
  --windowed \
  --name "桌面小猫" \
  --add-data "pet_res:pet_res" \
  --icon pet_res/skins/skin-xiaoxin.png \
  main.py

echo "==> 完成"
echo "产物: $(pwd)/dist/桌面小猫.app"
echo "把 dist/桌面小猫.app 发给 Mac 用户即可（对方右键打开，或 xattr -dr com.apple.quarantine）"