@echo off
rem 桌面小猫 跨平台版 —— Windows 打包脚本
rem 在 Windows 机器上双击运行，生成 桌面小猫.exe
chcp 65001 >nul
cd /d %~dp0

echo ==^> 检查依赖
python -m pip install --quiet -r requirements.txt

echo ==^> 清理旧构建
rmdir /s /q build 2>nul
rmdir /s /q dist 2>nul

echo ==^> 使用 PyInstaller 打包
python -m PyInstaller --noconfirm --clean ^
  --windowed ^
  --name "桌面小猫" ^
  --add-data "pet_res;pet_res" ^
  --icon pet_res/skins/skin-xiaoxin.png ^
  main.py

echo ==^> 完成
echo 产物: %cd%\dist\桌面小猫.exe
echo 把 dist\桌面小猫.exe 发给 Windows 用户即可（双击运行，无需安装）