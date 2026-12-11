#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
桌面小猫 - 跨平台版 (macOS + Windows)
基于 PySide6 (Qt)，同一份代码在 Mac 打包 .app、在 Windows 打包 .exe
"""
import sys
import os
import math
import json
import random
import subprocess
import time
from pathlib import Path

from PySide6.QtCore import (Qt, QSize, QPoint, QPointF, QRectF, QTimer,
                            QStandardPaths, QObject, Signal)
from PySide6.QtGui import (QPainter, QPixmap, QIcon, QFont, QFontDatabase,
                           QPainterPath, QColor, QPen, QBrush, QAction,
                           QKeySequence, QFontMetrics, QImage)
from PySide6.QtWidgets import (QApplication, QWidget, QMenu, QGridLayout,
                               QScrollArea, QVBoxLayout, QHBoxLayout, QLabel,
                               QDialog, QCheckBox, QComboBox, QPushButton,
                               QSlider, QFileDialog, QWidgetAction, QMessageBox,
                               QFrame, QSizePolicy, QToolButton)

APP_NAME = "桌面小猫"

# ---------- 路径处理（跨平台） ----------
def app_data_dir() -> Path:
    if sys.platform == "darwin":
        base = Path.home() / "Library/Application Support/桌面小猫"
    elif os.name == "nt":
        base = Path(os.environ.get("APPDATA", str(Path.home()))) / "桌面小猫"
    else:
        base = Path.home() / ".桌面小猫"
    base.mkdir(parents=True, exist_ok=True)
    return base

def resource_dir() -> Path:
    # PyInstaller 打包后资源在 _MEIPASS；开发时在项目目录
    if getattr(sys, "_MEIPASS", None):
        return Path(sys._MEIPASS) / "pet_res"
    return Path(__file__).parent / "pet_res"

DATA_DIR = app_data_dir()
RES_DIR = resource_dir()
SKIN_DIR = RES_DIR / "skins"
BUBBLE_DIR = RES_DIR / "bubbles"

# ---------- 牛马语录（100 条） ----------
CHEER_QUOTES = [
    "闹钟一响，牛马起床。",
    "乾坤未定，你我皆是黑马；闹钟一响，你我皆是牛马。",
    "牛不吟，马不叫，小小牛马，收到收到。",
    "条条大路当牛马。",
    "周末双休的叫牛马，单休的叫战马，不休的是旋转木马。",
    "不要问我放不放假，牛马哪有假，牛马只有驾驾驾。",
    "你是我到不了的罗马，我是你看不懂的牛马。",
    "做一天和尚撞一天钟，坐一天牛马发一天疯。",
    "牛马一生不得闲，得闲已与山共眠。",
    "智者不入爱河，牛马不知死活，继续加油。",
    "天天打工天天愁，天天加班像马喽。",
    "我也想出生在罗马，结果却变成了牛马。",
    "条条大路通罗马，为什么我又是骡又是马。",
    "早起的鸟儿有虫吃，早起的牛马有班上。",
    "老板画的饼太多，我都要吃成三高牛马了。",
    "别问牛马几点了，牛马没有时间观念，只有加班观念。",
    "曾经我也以为自己是千里马，后来发现自己是骡子。",
    "人给牛马画饼，牛马给自己打气，开工！",
    "牛马从不躺平，牛马躺着也在数PPT。",
    "你把牛马当人看，牛马就给你拼命干。",
    "早上一杯美式，牛马开始神力。",
    "上班摸鱼要记住，牛马也要保持电量。",
    "下班后我是我自己，上班时我是牛马。",
    "牛马虽苦，但牛马从不矫情，因为矫情加不了工资。",
    "干完这一单还有下一单，牛马永远在路上。",
    "天将降大任于斯人也，必先苦其心志，劳其牛马。",
    "横批：继续打工。上联：牛马一生。下联：打工人魂。",
    "我是牛马我骄傲，闹钟一响我就跑。",
    "早八人早八魂，早八都是人上人——牛马上人。",
    "牛马不配有假期，但牛马配得上一句：加油。",
    "牛马脚下有风浪，心中也要有太阳。",
    "做牛做马不丢人，丢人的是不开心地做。",
    "打工不狠，站不稳；牛马不让，累到天亮。",
    "你不冲我不冲，业绩绩效一起空；你努力我努力，牛马也能出奇迹。",
    "今天也辛苦了，加个鸡腿犒劳犒劳自己。",
    "工作虐我千百遍，我待工作如初恋——才怪，摸会儿鱼。",
    "搬砖不烫手，烫手是心寒；赚钱不寒碜，寒碜是拖欠。",
    "苦一点，累一点，都是为了以后更苦——不如现在笑一笑。",
    "富贵不能淫，贫贱不能移，威压不能屈，牛马今日照常雄起。",
    "条条大路通罗马，我先回我的牛马棚——但明天照样元气开工！",
    "上辈子作恶多端，这辈子做牛马早起上班。",
    "牛马：干活避雨避暑。打工人：上班风雨无阻。",
    "牛累了会休息，牛马累了喝口奶茶继续干。",
    "牛马：老板画饼我画圈，绕来绕去还在原地转。",
    "牛马不问前程，牛马只问这个月发不发工资。",
    "打工人的命也是命，牛马的命是牛马命。",
    "宁可睡地板，也要当老板——后来发现还是当牛马踏实。",
    "牛马打工图啥？图一个早八到晚十的稳定。",
    "凌晨四点的洛杉矶我没见过，凌晨四点的DDL我倒见了不少。",
    "世界上本没有路，走的人多了，就成了牛马的加班路。",
    "笑死，大家都不容易，甩锅何必难为牛马。",
    "牛马的自由，是有时间刷手机的自由。",
    "一杯拿铁敬自由，一碗泡面敬加班。",
    "今天开会两小时，核心内容三句话：加油、努力、卷。",
    "老板说年轻就要多吃苦，我说苦我已经吃出三高来了。",
    "天气太热了，老板画的饼都晒化了，牛马没得吃了。",
    "薪资保密，加班公开，牛马透明人生。",
    "牛马的生活没有撤退可言，只有下班后的抱抱自己。",
    "我这条牛马的命，是红牛给的。",
    "干饭不积极，思想有问题；牛马干饭，永远是第一名。",
    "工作使我快乐，快乐使我加班，加班使老板快乐。",
    "办公室没有空调，但牛马心里有火。",
    "梦想还是要有的，万一哪天换匹马呢。",
    "打工人在路上，牛马在线上。",
    "今日份牛马语录：先活着，后摸鱼。",
    "牛马打工人的自我修养：嘴上说摆烂，手上没停过。",
    "没有什么是一杯奶茶解决不了的，如果有，就是两杯。",
    "别人卷是内卷，牛马卷是内啥？是内耗。",
    "给生活比个耶，给工作加个班，给牛马点个赞。",
    "不懂就问：牛马下班后该不该回消息？答：不该，但回。",
    "做牛马的快乐，就是每个月的工资日。",
    "牛马的手机里没有未读的快乐，全是未回的群消息。",
    "今天也是元气满满的一天呢——谁让牛马没有病假。",
    "办公桌上的绿萝，比牛马还卷。",
    "牛马不需要情绪管理，牛马只需要能量管理：火锅、烧烤、奶茶。",
    "加班费是不可能有的，加班福报是确实存在的。",
    "把牛马比作打工人是不礼貌的，牛马至少周末还休息。",
    "打工人三大错觉：快下班了、要发工资了、老板看到了我的努力。",
    "牛马复位，热情满格，今天又是「冲业绩」的一天。",
    "别问牛马在干什么，牛马在等下班。",
    "牛马的工位，就是牛马的草原。",
    "老板说今年公司很困难，牛马说今年我比公司更困难。",
    "一头牛的成功，是拉出更多砖；一只马的成功，是跑完更多单。",
    "今日牛马目标：不多事，不惹事，把手上的事干完。",
    "用最贵的眼霜，熬最深的夜，这就是牛马的态度。",
    "周末的理想：睡到自然醒；周末的牛马：材料没写完。",
    "牛马的羊毛，薅着薅着就秃了。",
    "牛马牛马，牛气冲天，马到成功，先到工位再说。",
    "开会一时爽，会后火葬场，牛马最懂这个理。",
    "思前想后，牛马还是决定把这份修炼手册背下来。",
    "牛马的KPI是老板定的，牛马的命是自己的。",
    "打工人的崩溃往往在一瞬间，牛马的崩溃经常在下班前一分钟。",
    "今天不努力，明天努力找工作，牛马永远向前。",
    "别慌，月亮也正在大海某处迷茫——牛马也在工位上迷茫。",
    "愿每个牛马，都能在工位上遇到温柔的人。",
    "牛马同行，打工最强；牛马同心，工资涨薪。",
    "雷打不动，牛马早到；风吹扬帆，继续上班。",
    "加班到秃头，牛马也骄傲——因为我挣钱，也救自己的发际线。",
    "牛马的青春，就是献给工位的温柔岁月。",
    "好好工作，好好生活，牛马也有春天。",
]

# ---------- 工具函数 ----------
def open_app(path: str, name: str = ""):
    """跨平台打开应用。path 可能是 .app(exe 目录) 或可执行文件"""
    if not path or not os.path.exists(path):
        return False
    try:
        if sys.platform == "darwin":
            # macOS：优先用 open 命令打开 .app
            subprocess.Popen(["open", path], stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)
        else:
            # Windows：startfile 处理 .exe/.lnk；否则直接 shell start
            os.startfile(path)
        return True
    except Exception:
        try:
            if os.name == "nt":
                subprocess.Popen(["cmd", "/c", "start", "", path],
                                 shell=True)
            else:
                subprocess.Popen([path])
            return True
        except Exception:
            return False


def app_icon_for_path(path: str) -> QIcon:
    """获取应用图标：优先系统图标，失败则生成首字母图标"""
    if path and os.path.exists(path):
        from PySide6.QtWidgets import QFileIconProvider
        try:
            if sys.platform == "darwin":
                icon = _mac_app_icon(path)
                if icon and not icon.isNull():
                    return icon
            else:
                # Windows/Linux：Qt 自带 provider 读 .exe/.lnk 系统图标
                prov = QFileIconProvider()
                qfi = _qt_file_info(path)
                icon = prov.icon(qfi)
                if icon and not icon.isNull():
                    return icon
        except Exception:
            pass
    return _letter_icon(Path(path).stem[:1].upper() or "A")


def _qt_file_info(path):
    from PySide6.QtCore import QFileInfo
    return QFileInfo(path)


def _mac_app_icon(path: str) -> QIcon:
    """macOS 直接从 .app 包的 Resources 里加载图标（icns/png）"""
    try:
        app_dir = Path(path)
        if app_dir.suffix.lower() != ".app":
            return None
        res = app_dir / "Contents" / "Resources"
        # 1) 优先读 Info.plist 的 CFBundleIconFile
        icon_name = None
        plist = app_dir / "Contents" / "Info.plist"
        if plist.exists():
            try:
                import plistlib
                with open(plist, "rb") as f:
                    info = plistlib.load(f)
                icon_name = info.get("CFBundleIconFile")
            except Exception:
                pass
        candidates = []
        if icon_name:
            base = icon_name
            if not Path(base).suffix:
                base += ".icns"
            candidates.append(res / base)
        # 2) 扫描 Resources 下所有图标文件
        if res.exists():
            for ext in ("icns", "png", "tiff", "jpeg", "jpg"):
                candidates.extend(res.glob(f"*.{ext}"))
        for c in candidates:
            if c.exists():
                px = QPixmap(str(c))
                if not px.isNull():
                    return QIcon(px)
    except Exception:
        pass
    return None


def _letter_icon(letter: str) -> QIcon:
    """生成圆形字母占位图标"""
    pixmap = QPixmap(64, 64)
    pixmap.fill(Qt.GlobalColor.transparent)
    from PySide6.QtCore import Qt as _Qt, QSize as _QSize
    p = QPainter(pixmap)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setBrush(QColor(120, 130, 160))
    p.setPen(Qt.PenStyle.NoPen)
    p.drawRoundedRect(QRectF(0, 0, 64, 64), 16, 16)
    p.setPen(QColor("white"))
    f = QFont(QFontDatabase.systemFont(QFontDatabase.SystemFont.GeneralFont))
    f.setPixelSize(30)
    p.setFont(f)
    p.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, letter)
    p.end()
    return QIcon(pixmap)


# ---------- 默认应用定义（跨平台路径） ----------
def default_apps() -> list:
    if sys.platform == "darwin":
        return [
            {"name": "飞书", "bundle": "com.electron.lark", "path": "/Applications/Lark.app"},
            {"name": "计算器", "bundle": "com.apple.calculator", "path": "/System/Applications/Calculator.app"},
            {"name": "备忘录", "bundle": "com.apple.Notes", "path": "/System/Applications/Notes.app"},
            {"name": "日历", "bundle": "com.apple.iCal", "path": "/System/Applications/Calendar.app"},
        ]
    else:
        # Windows 常见路径探测
        pd = os.environ.get("PROGRAMFILES", "C:/Program Files")
        pd86 = os.environ.get("PROGRAMFILES(X86)", "C:/Program Files (x86)")
        calc = os.path.join(os.environ.get("WINDIR", "C:/Windows"),
                            "System32", "calc.exe")
        notepad = os.path.join(os.environ.get("WINDIR", "C:/Windows"),
                               "System32", "notepad.exe")
        mspaint = os.path.join(os.environ.get("WINDIR", "C:/Windows"),
                               "System32", "mspaint.exe")
        return [
            {"name": "计算器", "bundle": "", "path": calc},
            {"name": "记事本", "bundle": "", "path": notepad},
            {"name": "画图", "bundle": "", "path": mspaint},
            {"name": "飞书", "bundle": "", "path": find_feishu(pd, pd86)},
        ]


def find_feishu(pd, pd86) -> str:
    cands = [
        os.path.join(pd, "Feishu", "Feishu.exe"),
        os.path.join(pd, "Lark", "Lark.exe"),
        os.path.join(pd86, "Feishu", "Feishu.exe"),
        os.path.join(pd86, "Lark", "Lark.exe"),
    ]
    for c in cands:
        if os.path.exists(c):
            return c
    return ""


# ---------- 数据持久化 ----------
SELF_CFG = os.path.join(str(DATA_DIR), "config.json")

def load_cfg():
    try:
        with open(SELF_CFG, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def save_cfg(cfg):
    try:
        with open(SELF_CFG, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

def panel_conf() -> dict:
    cfg = load_cfg()
    return cfg

def set_conf(d):
    cfg = load_cfg()
    cfg.update(d)
    save_cfg(cfg)

# ============================================================
#  宠物窗口主类
# ============================================================
BASE = 260.0  # 基坐标尺寸

def QFontDB():
    from PySide6.QtGui import QFontDatabase
    return QFont(QFontDatabase.systemFont(QFontDatabase.SystemFont.GeneralFont))


class PetWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint |
                            Qt.WindowType.WindowStaysOnTopHint |
                            Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowTitle(APP_NAME)
        self._scale = float(panel_conf().get("petScale", 1.0))
        self._scale = max(0.3, min(self._scale, 3.0))

        # 皮肤
        self.skins = self._load_skins()
        self.current_skin = 0
        self.current_skin = max(0, min(int(panel_conf().get("currentSkinIndex", 0)),
                                       len(self.skins) - 1))

        # 气泡
        self.bubble = self._load_bubble()

        # 提醒状态
        self.reminder_text = ""
        self.reminder_until = 0.0
        self._next_reminder_at = None
        self._next_cheer_at = None

        # 缩放状态
        self._resize_mode = False
        self._resize_start_scale = 1.0
        self._resize_start_mouse = QPointF()
        self._drag_start = None

        # 应用栏
        self.app_bar_visible = False
        self.app_bar_items = []
        self.app_bar_drag_index = None
        self.app_bar_drag_start = QPointF()
        self._app_bar_hide_timer = QTimer(self)
        self._app_bar_hide_timer.setSingleShot(True)
        self._app_bar_hide_timer.timeout.connect(self.hide_app_bar)

        # 角标字典：app name -> int
        self.app_badges = {}
        self._badge_timer = QTimer(self)
        self._badge_timer.timeout.connect(self.poll_badges)
        self._badge_timer.start(3000)

        # 提醒主循环
        self._check_timer = QTimer(self)
        self._check_timer.timeout.connect(self.check_reminders)
        self._check_timer.start(200)  # 0.2s

        self.setMouseTracking(True)
        self._load_config_apps()
        self._resize_window()

    # ---------- 资源加载 ----------
    def _load_skins(self):
        skins = []
        if not SKIN_DIR.exists():
            SKIN_DIR.mkdir(parents=True, exist_ok=True)
        for f in sorted(SKIN_DIR.glob("*.png")):
            pix = QPixmap(str(f))
            if not pix.isNull():
                skins.append({"name": f.stem, "pix": pix})
        return skins

    def _load_bubble(self):
        b = BUBBLE_DIR / "bubble-1.png"
        if b.exists():
            pix = QPixmap(str(b))
            if not pix.isNull():
                return pix
        return None

    def _load_config_apps(self):
        apps = panel_conf().get("appBarApps")
        if isinstance(apps, list) and apps:
            self.apps_meta = apps
        else:
            self.apps_meta = default_apps()
            set_conf({"appBarApps": self.apps_meta})

    # ---------- 窗口尺寸 ----------
    def _resize_window(self):
        w = int(BASE * self._scale)
        h = int(BASE * self._scale)
        self.setFixedSize(w, h)
        self.update()

    def _set_scale(self, s):
        s = max(0.3, min(s, 3.0))
        if abs(s - self._scale) < 0.001:
            return
        self._scale = s
        set_conf({"petScale": s})
        self._resize_window()

    # ---------- 应用栏几何 ----------
    APP_BAR_DIAM = 52.0
    APP_BAR_RADIUS = 100.0
    APP_BAR_CX = 125.0
    APP_BAR_CY = 130.0
    APP_BAR_START = 100.0
    APP_BAR_END = 245.0

    def _arc_pos(self, index, count):
        if count <= 1:
            frac = 0.0
        else:
            frac = index / (count - 1)
        ang = math.radians(self.APP_BAR_START + (self.APP_BAR_END - self.APP_BAR_START) * frac)
        x = self.APP_BAR_CX + self.APP_BAR_RADIUS * math.cos(ang)
        y = self.APP_BAR_CY + self.APP_BAR_RADIUS * math.sin(ang)
        return QPointF(x, y)

    def rebuild_app_bar(self):
        """根据 apps_meta 构建 apply 栏条目（含加号），位置持久化"""
        items = []
        cfg = panel_conf()
        saved_pos = cfg.get("appBarPos", {})
        for i, meta in enumerate(self.apps_meta):
            name = meta.get("name", "App")
            path = meta.get("path", "") or ""
            icon = app_icon_for_path(path)
            center = saved_pos.get(name)
            if not center:
                center = self._arc_pos(i, len(self.apps_meta))
            items.append({
                "name": name, "path": path, "icon": icon,
                "center": QPointF(center[0], center[1]),
                "diameter": self.APP_BAR_DIAM, "is_add": False,
            })
        # 加号
        add_pos = saved_pos.get("+")
        if not add_pos:
            add_pos = self._next_free_spot()
        items.append({
            "name": "+", "path": "", "icon": None,
            "center": QPointF(add_pos[0], add_pos[1]),
            "diameter": 38.0, "is_add": True,
        })
        self.app_bar_items = items

    def _next_free_spot(self):
        existing = [i["center"] for i in
                    [{"center": QPointF(v[0], v[1])} for v in
                     panel_conf().get("appBarPos", {}).values()]]
        for step in range(64):
            frac = step / 63.0
            ang = math.radians(self.APP_BAR_START + (self.APP_BAR_END - self.APP_BAR_START) * frac)
            p = QPointF(self.APP_BAR_CX + self.APP_BAR_RADIUS * math.cos(ang),
                        self.APP_BAR_CY + self.APP_BAR_RADIUS * math.sin(ang))
            if all((p - e).manhattanLength() > 60 for e in existing):
                return (p.x(), p.y())
        return (60.0, 60.0)

    def save_app_bar(self):
        pos = {}
        for it in self.app_bar_items:
            pos[it["name"]] = (it["center"].x(), it["center"].y())
        set_conf({"appBarPos": pos,
                  "appBarApps": [{"name": i["name"], "path": i["path"],
                                  "bundle": i.get("bundle", "")} for i in
                                 self.apps_meta]})

    # ---------- 应用栏显示/隐藏 ----------
    def toggle_app_bar(self):
        if not self.app_bar_visible:
            self.rebuild_app_bar()
            self.app_bar_visible = True
            self._start_app_bar_hide_timer()
        else:
            self.hide_app_bar()
        self.update()

    def hide_app_bar(self):
        self._app_bar_hide_timer.stop()
        self.app_bar_visible = False
        self.update()

    def _start_app_bar_hide_timer(self):
        self._app_bar_hide_timer.start(5000)

    def _hit_app_item(self, pos_win):
        """pos_win 是窗口坐标，返回命中的条目下标或 None"""
        s = self._scale
        best = None
        best_d = 30 * s
        for i, it in enumerate(self.app_bar_items):
            c = it["center"]
            dxp = pos_win.x() - c.x() * s
            dyp = pos_win.y() - c.y() * s
            d = math.hypot(dxp, dyp)
            if d < best_d:
                best_d = d
                best = i
        return best

    # ---------- 绘制 ----------
    def paintEvent(self, event):
        if not self.skins:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        s = self._scale
        p.scale(s, s)
        skin = self.skins[self.current_skin]["pix"]

        # 阴影
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(0, 0, 0, 40))
        p.drawEllipse(QRectF(55, 10, 150, 18))

        # 宠物（提醒时缩小让位）
        bounce = math.sin(time.time() * 2.4) * 4
        if time.time() < self.reminder_until:
            p.drawPixmap(QRectF((BASE - 110) / 2, 26, 110, 110),
                         skin, QRectF(0, 0, skin.width(), skin.height()))
        else:
            p.drawPixmap(QRectF(10, 24 + bounce, 240, 240),
                         skin, QRectF(0, 0, skin.width(), skin.height()))

        # 应用栏
        if self.app_bar_visible and self.app_bar_items:
            self._draw_app_bar(p)

        # 提醒气泡
        if time.time() < self.reminder_until and self.reminder_text:
            self._draw_bubble(p)

        p.end()

    def _draw_app_bar(self, p: QPainter):
        for it in self.app_bar_items:
            dia = it["diameter"]
            rect = QRectF(it["center"].x() - dia / 2, it["center"].y() - dia / 2,
                          dia, dia)
            if it["is_add"]:
                # 加号
                p.setBrush(QColor(235, 235, 235, 245))
                p.setPen(QPen(QColor(140, 140, 140, 230), 2))
                p.drawEllipse(rect)
                p.setPen(QPen(QColor(90, 90, 90), 5, Qt.PenStyle.SolidLine,
                              Qt.PenCapStyle.RoundCap))
                ln = dia * 0.34
                cx, cy = rect.center().x(), rect.center().y()
                p.drawLine(QPointF(cx - ln / 2, cy), QPointF(cx + ln / 2, cy))
                p.drawLine(QPointF(cx, cy - ln / 2), QPointF(cx, cy + ln / 2))
                continue
            icon = it["icon"]
            if icon and not icon.isNull():
                # 圆形裁剪绘制图标
                path = QPainterPath()
                path.addEllipse(rect)
                p.save()
                p.setClipPath(path)
                pm = icon.pixmap(64, 64)
                dx = pm.width() * (dia / max(pm.width(), pm.height()))
                dy = pm.height() * (dia / max(pm.width(), pm.height()))
                p.drawPixmap(QRectF(rect.center().x() - dx / 2,
                                    rect.center().y() - dy / 2, dx, dy),
                             pm, QRectF(0, 0, pm.width(), pm.height()))
                p.restore()
            else:
                # 圆底 + 首字母
                p.setBrush(QColor(235, 235, 235, 240))
                p.setPen(QPen(QColor(170, 170, 170), 2))
                p.drawEllipse(rect)
                p.setPen(QColor(80, 80, 80))
                f = QFontDB()
                f.setPixelSize(16)
                p.setFont(f)
                p.drawText(rect, Qt.AlignmentFlag.AlignCenter,
                           it["name"][:1])
            # 未读角标
            badge = self.app_badges.get(it["name"], 0)
            if badge > 0:
                self._draw_badge(p, rect, badge)

    def _draw_badge(self, p: QPainter, rect: QRectF, count: int):
        d = 22.0
        cx = rect.right() - 2
        cy = rect.top() + 2
        br = QRectF(cx - d, cy - d, d, d)
        p.save()
        p.setBrush(QColor(230, 50, 50))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(br)
        p.setPen(QColor("white"))
        f = QFontDB()
        f.setPixelSize(11)
        p.setFont(f)
        text = "99+" if count > 99 else str(count)
        p.drawText(br, Qt.AlignmentFlag.AlignCenter, text)
        p.restore()

    def _draw_bubble(self, p: QPainter):
        if not self.bubble:
            return
        wp, hp = self.bubble.width(), self.bubble.height()
        top_pad = 6.0
        bubble_bottom = 142.0
        avail_h = max(90.0, BASE - top_pad - bubble_bottom)
        max_w = BASE * 0.82

        f = QFontDB()
        f.setPixelSize(17)
        fm = QFontMetrics(f)
        # 迭代放大气泡容纳文字
        draw_w = 180.0
        text = self.reminder_text
        for _ in range(6):
            text_w = draw_w * 0.66
            tw = fm.boundingRect(0, 0, int(text_w), 300,
                                 Qt.TextFlag.TextWordWrap, text).width()
            th = fm.boundingRect(0, 0, int(text_w), 300,
                                 Qt.TextFlag.TextWordWrap, text).height()
            need_h = th + 16
            need_w = (need_h / 0.58) * (wp / hp)
            if need_w > draw_w:
                draw_w = min(need_w, max_w)
            if draw_w >= max_w:
                break
        draw_w = max(draw_w, 150.0)
        draw_w = min(draw_w, avail_h * (wp / hp))
        draw_h = draw_w * (hp / wp)
        x = (BASE - draw_w) / 2
        y = BASE - top_pad - draw_h
        p.drawPixmap(QRectF(x, y, draw_w, draw_h), self.bubble,
                     QRectF(0, 0, wp, hp))
        # 文字
        text_w = draw_w * 0.66
        fm2 = QFontMetrics(f)
        th2 = fm2.boundingRect(0, 0, int(text_w), 300,
                               Qt.TextFlag.TextWordWrap, text).height()
        label_rect = QRectF(x + (draw_w - text_w) / 2,
                            y + (draw_h - max(th2, 20)) / 2,
                            text_w, max(th2, 20))
        p.setPen(QColor(60, 50, 45))
        p.setFont(f)
        p.drawText(label_rect, Qt.TextFlag.TextWordWrap |
                   Qt.AlignmentFlag.AlignCenter, text)

    # ---------- 鼠标事件 ----------
    def mousePressEvent(self, event):
        self._mouse_screen_start = event.globalPosition().toPointF()
        # 应用栏可见时优先命中图标 -> 拖拽图标
        if self.app_bar_visible:
            idx = self._hit_app_item(event.position())
            if idx is not None:
                self.app_bar_drag_index = idx
                self.app_bar_drag_start = event.globalPosition().toPointF()
                self._start_app_bar_hide_timer()
                event.accept()
                return
        self._drag_start = self._mouse_screen_start
        self.update()

    def mouseMoveEvent(self, event):
        if self.app_bar_drag_index is not None:
            idx = self.app_bar_drag_index
            if 0 <= idx < len(self.app_bar_items):
                # 屏幕坐标 -> 窗口坐标 -> 基坐标
                gp = event.globalPosition().toPointF()
                local = self.mapFromGlobal(gp.toPoint())
                it = self.app_bar_items[idx]
                half = it["diameter"] / 2
                bx = local.x() / self._scale
                by = local.y() / self._scale
                it["center"] = QPointF(max(half, min(bx, BASE - half)),
                                       max(half, min(by, BASE - half)))
                self.update()
            return
        if self._drag_start is not None:
            gp = event.globalPosition().toPointF()
            delta = gp - self._drag_start
            self.window().move(self.window().pos() + delta.toPoint())
            self._drag_start = gp
            self.update()

    def mouseReleaseEvent(self, event):
        # 应用栏拖拽/点击
        if self.app_bar_drag_index is not None:
            idx = self.app_bar_drag_index
            self.app_bar_drag_index = None
            gp = event.globalPosition().toPointF()
            moved = (gp - self.app_bar_drag_start).manhattanLength()
            it = self.app_bar_items[idx] if idx < len(self.app_bar_items) else None
            if it is None:
                return
            if moved < 6:
                self._handle_app_tap(idx)
            else:
                self.save_app_bar()
            return
        self._drag_start = None
        # 单击判定
        gp = event.globalPosition().toPointF()
        if self._mouse_screen_start:
            moved = (gp - self._mouse_screen_start).manhattanLength()
            if moved < 6:
                if self.app_bar_visible:
                    hit = self._hit_app_item(event.position())
                    if hit is not None:
                        self._handle_app_tap(hit)
                    else:
                        self.hide_app_bar()
                else:
                    if time.time() < self.reminder_until:
                        self.reminder_until = 0.0
                        self.reminder_text = ""
                        self.update()
                    else:
                        self.toggle_app_bar()

    def wheelEvent(self, event):
        delta = event.angleDelta().y()
        if delta == 0:
            return
        step = 0.06 if delta > 0 else -0.06
        self._set_scale(self._scale + step)

    def contextMenuEvent(self, event):
        self._show_context_menu(event.globalPos())

    # ---------- 应用栏点击 ----------
    def _handle_app_tap(self, idx):
        it = self.app_bar_items[idx]
        if it["is_add"]:
            self._pick_app_to_add()
            return
        if it.get("path") and os.path.exists(it["path"]):
            open_app(it["path"])
            self.hide_app_bar()
        else:
            self._replace_app_dialog(idx)

    def _pick_app_to_add(self):
        if sys.platform == "darwin":
            from PySide6.QtWidgets import QFileDialog
            path = QFileDialog.getExistingDirectory(
                self, "选择应用（.app）", "/Applications")
            if path and os.path.isdir(path):
                name = Path(path).stem
                self.apps_meta.append({"name": name, "path": path, "bundle": ""})
                self.save_app_bar()
                self.toggle_app_bar()
        else:
            from PySide6.QtWidgets import QFileDialog
            path, _ = QFileDialog.getOpenFileName(
                self, "选择应用", os.environ.get("PROGRAMFILES", "C:/"),
                "应用程序 (*.exe *.lnk);;所有文件 (*.*)")
            if path:
                name = Path(path).stem
                self.apps_meta.append({"name": name, "path": path, "bundle": ""})
                self.save_app_bar()
                self.toggle_app_bar()

    def _replace_app_dialog(self, idx):
        if sys.platform == "darwin":
            from PySide6.QtWidgets import QFileDialog
            path = QFileDialog.getExistingDirectory(self, "更换应用", "/Applications")
            if path and os.path.isdir(path) and idx < len(self.apps_meta):
                self.apps_meta[idx] = {"name": Path(path).stem, "path": path, "bundle": ""}
                self.save_app_bar()
                self.rebuild_app_bar()
                self.update()
        else:
            from PySide6.QtWidgets import QFileDialog
            path, _ = QFileDialog.getOpenFileName(self, "更换应用",
                                                  os.environ.get("PROGRAMFILES", "C:/"),
                                                  "应用程序 (*.exe *.lnk);;所有文件 (*.*)")
            if path and idx < len(self.apps_meta):
                self.apps_meta[idx] = {"name": Path(path).stem, "path": path, "bundle": ""}
                self.save_app_bar()
                self.rebuild_app_bar()
                self.update()

    def _remove_app(self, idx):
        if 0 <= idx < len(self.apps_meta):
            self.apps_meta.pop(idx)
            self.save_app_bar()
            self.rebuild_app_bar()
            self.update()

    # ---------- 右键菜单 ----------
    def _show_context_menu(self, global_pos):
        menu = QMenu(self)
        # 皮肤子菜单
        skin_menu = menu.addMenu("更换形象")
        for i, sk in enumerate(self.skins[:40]):
            act = QAction(sk["name"], self)
            act.setCheckable(True)
            act.setChecked(i == self.current_skin)
            act.triggered.connect(lambda checked, ix=i: self._select_skin(ix))
            skin_menu.addAction(act)

        size_menu = menu.addMenu("调整大小")
        zoom_in = QAction("放大", self)
        zoom_in.triggered.connect(lambda: self._set_scale(self._scale * 1.15))
        size_menu.addAction(zoom_in)
        zoom_out = QAction("缩小", self)
        zoom_out.triggered.connect(lambda: self._set_scale(self._scale * 0.87))
        size_menu.addAction(zoom_out)
        reset = QAction("重置大小", self)
        reset.triggered.connect(lambda: self._set_scale(1.0))
        size_menu.addAction(reset)

        menu.addSeparator()
        settings = QAction("提醒设置…", self)
        settings.triggered.connect(self._show_reminder_dialog)
        menu.addAction(settings)
        menu.addSeparator()
        quit_act = QAction("退出", self)
        quit_act.triggered.connect(QApplication.quit)
        menu.addAction(quit_act)

        menu.exec(global_pos)

    def _select_skin(self, i):
        if 0 <= i < len(self.skins):
            self.current_skin = i
            set_conf({"currentSkinIndex": i})
            self.update()

    # ---------- 提醒 ----------
    @property
    def _reminders_enabled(self):
        return bool(panel_conf().get("remindersEnabled", True))

    @property
    def _water_enabled(self):
        return bool(panel_conf().get("reminderWater", True))

    @property
    def _sit_enabled(self):
        return bool(panel_conf().get("reminderSit", True))

    @property
    def _cheer_enabled(self):
        return bool(panel_conf().get("reminderCheer", True))

    @property
    def _interval_min(self):
        return max(int(panel_conf().get("reminderInterval", 30)), 5)

    def check_reminders(self):
        if not self._reminders_enabled:
            return
        now = time.time()
        if now < self.reminder_until:
            return
        # 语录随机
        if self._cheer_enabled:
            if self._next_cheer_at is None:
                self._schedule_cheer()
            elif now >= self._next_cheer_at:
                self._fire_cheer()
                return
        if now < self.reminder_until:
            return
        # 喝水/久坐
        if self._water_enabled or self._sit_enabled:
            if self._next_reminder_at is None:
                self._schedule_reminder()
            elif now >= self._next_reminder_at:
                self._fire_reminder()

    def _schedule_reminder(self):
        mins = self._interval_min
        jitter = mins * random.uniform(0.8, 1.2)
        self._next_reminder_at = time.time() + jitter * 60

    def _schedule_cheer(self):
        self._next_cheer_at = time.time() + random.uniform(600, 2100)

    def _fire_reminder(self):
        pool = []
        if self._water_enabled:
            pool.append("该喝水啦，起来喝口水吧~")
        if self._sit_enabled:
            pool.append("坐太久了，站起来伸个懒腰吧！")
        if not pool:
            self._schedule_reminder()
            return
        self.reminder_text = random.choice(pool)
        self.reminder_until = time.time() + 9
        self._next_reminder_at = None
        self._schedule_reminder()
        self.update()

    def _fire_cheer(self):
        self.reminder_text = random.choice(CHEER_QUOTES)
        self.reminder_until = time.time() + 9
        self._next_cheer_at = None
        self._schedule_cheer()
        self.update()

    # ---------- 提醒设置对话框 ----------
    def _show_reminder_dialog(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("提醒设置")
        dlg.setMinimumWidth(340)
        lay = QVBoxLayout(dlg)

        master = QCheckBox("开启定时提醒", dlg)
        master.setChecked(self._reminders_enabled)
        lay.addWidget(master)

        water = QCheckBox("喝水提醒", dlg)
        water.setChecked(self._water_enabled)
        lay.addWidget(water)
        sit = QCheckBox("久坐提醒", dlg)
        sit.setChecked(self._sit_enabled)
        lay.addWidget(sit)
        cheer = QCheckBox("牛马打气语录", dlg)
        cheer.setChecked(self._cheer_enabled)
        lay.addWidget(cheer)

        freq_row = QHBoxLayout()
        freq_row.addWidget(QLabel("提醒间隔："))
        freq = QComboBox(dlg)
        for label, val in [("15 分钟", 15), ("30 分钟", 30), ("45 分钟", 45),
                           ("60 分钟", 60), ("90 分钟", 90), ("120 分钟", 120)]:
            freq.addItem(label, val)
        cur = self._interval_min
        idx = min(range(freq.count()), key=lambda k: abs(freq.itemData(k) - cur))
        freq.setCurrentIndex(idx)
        freq_row.addWidget(freq)
        lay.addLayout(freq_row)

        btn_row = QHBoxLayout()
        preview = QPushButton("预览提醒", dlg)
        ok = QPushButton("确定", dlg)
        btn_row.addWidget(preview)
        btn_row.addStretch()
        btn_row.addWidget(ok)
        lay.addLayout(btn_row)

        preview.clicked.connect(lambda: self._fire_cheer())
        ok.clicked.connect(dlg.accept)
        if dlg.exec() == QDialog.Accepted:
            set_conf({
                "remindersEnabled": master.isChecked(),
                "reminderWater": water.isChecked(),
                "reminderSit": sit.isChecked(),
                "reminderCheer": cheer.isChecked(),
                "reminderInterval": freq.currentData(),
            })
            # 立即重排定时器
            self._next_reminder_at = None
            self._next_cheer_at = None

    # ---------- 未读角标轮询（跨平台：mac 读 Dock，win 尽力而为） ----------
    def poll_badges(self):
        try:
            if sys.platform == "darwin":
                badges = self._read_dock_badges_mac()
            else:
                badges = {}
            changed = False
            for it in self.app_bar_items:
                if it["is_add"]:
                    continue
                name = it["name"]
                val = badges.get(name, 0)
                if self.app_badges.get(name) != val:
                    self.app_badges[name] = val
                    changed = True
            if changed:
                self.update()
        except Exception:
            pass

    # ---------- macOS Dock 角标（ctypes 调 AX，无需 pyobjc） ----------
    def _read_dock_badges_mac(self):
        badges = {}
        try:
            import ctypes
            import ctypes.util
            fw = ctypes.cdll.LoadLibrary("/System/Library/Frameworks/ApplicationServices.framework/ApplicationServices")
            cf = ctypes.cdll.LoadLibrary(ctypes.util.find_library("CoreFoundation") or "/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation")

            AXUIElementCreateApplication = fw.AXUIElementCreateApplication
            AXUIElementCreateApplication.restype = ctypes.c_void_p
            AXUIElementCreateApplication.argtypes = [ctypes.c_int]

            AXUIElementCopyAttributeValue = fw.AXUIElementCopyAttributeValue
            AXUIElementCopyAttributeValue.restype = ctypes.c_int
            AXUIElementCopyAttributeValue.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)]

            CFStringCreateWithCString = cf.CFStringCreateWithCString
            CFStringCreateWithCString.restype = ctypes.c_void_p
            CFStringCreateWithCString.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_uint32]

            CFGetTypeID = cf.CFGetTypeID
            CFGetTypeID.restype = ctypes.c_ulong
            CFGetTypeID.argtypes = [ctypes.c_void_p]

            CFArrayGetTypeID = cf.CFArrayGetTypeID
            CFArrayGetTypeID.restype = ctypes.c_ulong

            CFStringGetTypeID = cf.CFStringGetTypeID
            CFStringGetTypeID.restype = ctypes.c_ulong

            CFArrayGetCount = cf.CFArrayGetCount
            CFArrayGetCount.restype = ctypes.c_long
            CFArrayGetCount.argtypes = [ctypes.c_void_p]

            CFArrayGetValueAtIndex = cf.CFArrayGetValueAtIndex
            CFArrayGetValueAtIndex.restype = ctypes.c_void_p
            CFArrayGetValueAtIndex.argtypes = [ctypes.c_void_p, ctypes.c_long]

            CFStringGetCString = cf.CFStringGetCString
            CFStringGetCString.restype = ctypes.c_int
            CFStringGetCString.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_long, ctypes.c_uint32]

            CFRelease = cf.CFRelease
            CFRelease.argtypes = [ctypes.c_void_p]

            kCFStringEncodingUTF8 = 0x08000100
            kAXErrorSuccess = 0

            def _str(attrib):
                cfstr = CFStringCreateWithCString(None, attrib, kCFStringEncodingUTF8)
                return cfstr

            def _get_str(element, attrib):
                key = _str(attrib)
                val = ctypes.c_void_p()
                err = AXUIElementCopyAttributeValue(element, key, ctypes.byref(val))
                if err != kAXErrorSuccess or not val.value:
                    return ""
                if CFGetTypeID(val.value) == CFStringGetTypeID():
                    buf = ctypes.create_string_buffer(512)
                    if CFStringGetCString(val.value, buf, 512, kCFStringEncodingUTF8):
                        return buf.value.decode("utf-8", "ignore")
                return ""

            def _children(element):
                key = _str("AXChildren")
                val = ctypes.c_void_p()
                err = AXUIElementCopyAttributeValue(element, key, ctypes.byref(val))
                if err != kAXErrorSuccess or not val.value:
                    return []
                if CFGetTypeID(val.value) != CFArrayGetTypeID():
                    return []
                count = CFArrayGetCount(val.value)
                out = []
                for i in range(count):
                    out.append(CFArrayGetValueAtIndex(val.value, i))
                return out

            # 找到 Dock（com.apple.dock）
            from PySide6.QtCore import QProcess
            # 用 ps 找 dock pid
            import subprocess
            dock_pid = None
            for line in subprocess.run(["ps", "-axco", "pid,comm"],
                                       capture_output=True, text=True).stdout.splitlines():
                if "Dock.app/Contents/MacOS/Dock" in line or line.strip().endswith("/Dock"):
                    parts = line.split()
                    if parts and parts[0].isdigit():
                        dock_pid = int(parts[0])
                        break
            if dock_pid is None:
                return badges

            dock_el = AXUIElementCreateApplication(dock_pid)
            if not dock_el:
                return badges

            AXUIElementCopyAttributeValue.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)]

            def walk(el, depth=0):
                if depth > 5:
                    return
                title = _get_str(el, "AXTitle")
                status = _get_str(el, "AXStatusLabel")
                if title:
                    n = 0
                    if status.isdigit():
                        n = int(status)
                    badges[title] = n
                for child in _children(el):
                    walk(child, depth + 1)

            walk(dock_el)
        except Exception:
            pass
        return badges


# ============================================================
#  程序入口
# ============================================================
def main():
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setQuitOnLastWindowClosed(False)
    if sys.platform == "darwin":
        app.setWindowIcon(QIcon(str(SKIN_DIR / "skin-xiaoxin.png"))
                          if (SKIN_DIR / "skin-xiaoxin.png").exists() else QIcon())

    win = PetWindow()
    win.show()
    # 定位到主屏右下角
    screen = app.primaryScreen()
    if screen:
        geo = screen.availableGeometry()
        win.move(geo.right() - win.width() - 30, geo.bottom() - win.height() - 30)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
