# 桌面小猫 · 跨平台版

同一份代码，在 **macOS** 和 **Windows** 都能跑的桌面宠物。
技术栈：**Python + PySide6 (Qt)**，透明悬浮窗口、154 种皮肤、定时提醒、快捷应用栏。

---

## 一、给最终用户（最快路径）

### ▶ Mac 用户
直接打开 `dist/桌面小猫.app`：
- 首次打开提示「无法验证开发者」→ **右键 → 打开 → 再点「打开」**
- 或命令行：`xattr -dr com.apple.quarantine 桌面小猫.app && open 桌面小猫.app`

### ▶ Windows 用户
需要在 Windows 电脑上先打包生成本地 exe（PyInstaller 不支持跨平台打包，必须在本机打）：

1. 安装 [Python 3.9+](https://www.python.org/downloads/)（勾选 Add to PATH）
2. 把整个项目文件夹发给 Windows 用户，他在项目目录打开命令行：
   ```
   python -m pip install -r requirements.txt
   build_win.bat
   ```
3. 打包完成后，`dist/桌面小猫.exe` 双击即可运行（无需安装到 Windows 的其他机器）。

---

## 二、功能清单

| 功能 | 说明 |
|---|---|
| 透明悬浮宠物 | 无边框、置顶、可拖拽移动，滚轮缩放 |
| 154 种皮肤 | 右键 → 更换形象 切换 |
| 定时提醒 | 喝水 / 久坐 / 100 条牛马打气语录随机掉落，可在提醒设置里开关 & 调频率 |
| 快捷应用栏 | 单击形象弹出；点击图标打开应用；`+` 添加应用；右键更换/移除；拖拽排列位置 |
| 未读角标 | macOS 下从 Dock 读取应用角标并显示（需辅助功能权限） |
| 5 秒自动消失 | 应用栏弹出后无操作自动隐藏，点击外部立即隐藏 |

---

## 三、开发 / 运行源码

```
python -m pip install -r requirements.txt
python main.py
```

配置自动保存到用户目录：
- macOS：`~/Library/Application Support/桌面小猫/config.json`
- Windows：`%APPDATA%/桌面小猫/config.json`

皮肤和气泡在 `pet_res/` 里，可自行添加 PNG。

---

## 四、打包

### macOS（在本机）
```
bash build_mac.sh
```
产物：`dist/桌面小猫.app`

### Windows（必须在 Windows 机器上）
```
build_win.bat
```
产物：`dist/桌面小猫.exe`

> ⚠️ PyInstaller 不能"跨平台打包"：Mac 只能打出 Mac 的 .app，Windows 的 exe 必须在 Windows 电脑上执行 `build_win.bat`。这是一个打包工具限制，不是代码限制。

---

## 五、macOS 未读角标（可选）
macOS 版读取其它应用的 Dock 角标需要**辅助功能权限**：
「系统设置 → 隐私与安全性 → 辅助功能」→ 添加 `桌面小猫` → 打开开关。
Windows 版暂无角标来源，自动跳过该功能。

---

## 六、目录结构
```
桌面小猫-跨平台/
├── main.py            # 主程序（跨平台）
├── pet_res/           # 资源（皮肤 skins/、气泡 bubbles/）
│   ├── skins/
│   └── bubbles/
├── requirements.txt    # 依赖
├── build_mac.sh        # Mac 打包脚本
├── build_win.bat       # Windows 打包脚本
└── dist/               # 打包产物（.app / .exe）
```