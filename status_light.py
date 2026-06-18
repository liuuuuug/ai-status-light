import sys
import json
from pathlib import Path
from PyQt5.QtWidgets import (QApplication, QWidget, QHBoxLayout, QVBoxLayout, QLabel,
                              QSystemTrayIcon, QMenu, QAction, QGraphicsDropShadowEffect,
                              QSlider, QPushButton, QCheckBox)
from PyQt5.QtCore import Qt, QFileSystemWatcher, QTimer
from PyQt5.QtGui import QColor, QPainter, QBrush, QRadialGradient

BASE_DIR = Path.home() / ".ai-status-light"
STATUS_DIR = BASE_DIR / "status"
CONFIG_FILE = BASE_DIR / "config.json"

DISPLAY_NAMES = {
    "mimo": "MiMo Code", "hermes": "Hermes", "codex": "Codex",
    "claude": "Claude", "copilot": "GitHub Copilot", "cursor": "Cursor",
    "windsurf": "Windsurf", "aider": "Aider", "bolt": "Bolt",
    "cline": "Cline", "roo": "Roo Code", "continue": "Continue",
    "cody": "Cody", "devin": "Devin", "openhands": "OpenHands",
    "junie": "Junie", "tabnine": "Tabnine", "amazonq": "Amazon Q",
}

STATES = {
    "running": {"color": "#FF3B30", "label": "Running"},
    "waiting": {"color": "#FF9500", "label": "Waiting"},
    "done":    {"color": "#34C759", "label": "Done"},
    "error":   {"color": "#FF2D55", "label": "Error"},
}

DEFAULT_CONFIG = {"opacity": 95, "always_on_top": True, "panel_width": 240, "click_through": False}


def load_config():
    if CONFIG_FILE.exists():
        try: return json.loads(CONFIG_FILE.read_text("utf-8"))
        except: pass
    return dict(DEFAULT_CONFIG)


def save_config(cfg):
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(cfg, indent=2), encoding="utf-8")


def read_all_statuses():
    results = {}
    if not STATUS_DIR.exists():
        return results
    for f in STATUS_DIR.glob("*.json"):
        try:
            d = json.loads(f.read_text("utf-8"))
            results[f.stem] = {"state": d.get("state", "running"), "message": d.get("message", "")}
        except:
            pass
    return results


class StatusDot(QWidget):
    def __init__(self, size=12, parent=None):
        super().__init__(parent)
        self.size = size
        self.setFixedSize(size, size)
        self.color = QColor("#8E8E93")

    def set_state(self, state):
        self.color = QColor(STATES.get(state, STATES["running"])["color"])
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        cx, cy = self.width() // 2, self.height() // 2
        r = self.size // 2
        glow = QRadialGradient(cx, cy, r * 2.5)
        glow.setColorAt(0, QColor(self.color.red(), self.color.green(), self.color.blue(), 40))
        glow.setColorAt(1, Qt.transparent)
        p.setBrush(QBrush(glow))
        p.setPen(Qt.NoPen)
        p.drawEllipse(cx - int(r * 2.5), cy - int(r * 2.5), int(r * 5), int(r * 5))
        grad = QRadialGradient(cx - r * 0.2, cy - r * 0.2, r)
        grad.setColorAt(0, self.color.lighter(130))
        grad.setColorAt(0.7, self.color)
        grad.setColorAt(1, self.color.darker(130))
        p.setBrush(QBrush(grad))
        p.setPen(Qt.NoPen)
        p.drawEllipse(cx - r, cy - r, r * 2, r * 2)
        hl = QRadialGradient(cx - r * 0.25, cy - r * 0.3, r * 0.35)
        hl.setColorAt(0, QColor(255, 255, 255, 100))
        hl.setColorAt(1, QColor(255, 255, 255, 0))
        p.setBrush(QBrush(hl))
        p.setPen(Qt.NoPen)
        p.drawEllipse(cx - int(r * 0.4), cy - int(r * 0.5), int(r * 0.7), int(r * 0.7))
        p.end()


class AgentRow(QWidget):
    def __init__(self, name, display, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 8, 16, 8)
        layout.setSpacing(10)
        self.dot = StatusDot(12)
        layout.addWidget(self.dot, alignment=Qt.AlignVCenter)
        text_layout = QVBoxLayout()
        text_layout.setContentsMargins(0, 0, 0, 0)
        text_layout.setSpacing(1)
        self.name_label = QLabel(display)
        self.name_label.setStyleSheet("color: #1c1c1e; font-size: 13px; font-weight: 500; font-family: 'SF Pro Text', -apple-system, 'Microsoft YaHei', sans-serif; background: transparent;")
        text_layout.addWidget(self.name_label)
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: #8e8e93; font-size: 11px; font-family: 'SF Pro Text', -apple-system, 'Microsoft YaHei', sans-serif; background: transparent;")
        text_layout.addWidget(self.status_label)
        layout.addLayout(text_layout, stretch=1)

    def update_state(self, state, message=""):
        info = STATES.get(state, STATES["running"])
        self.dot.set_state(state)
        label = info["label"]
        if message: label += f" - {message}"
        self.status_label.setText(label)
        self.status_label.setStyleSheet(f"color: {info['color']}; font-size: 11px; font-weight: 500; font-family: 'SF Pro Text', -apple-system, 'Microsoft YaHei', sans-serif; background: transparent;")


class SettingsPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.pp = parent
        self.cfg = load_config()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedWidth(220)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        c = QWidget()
        c.setObjectName("s")
        c.setStyleSheet("#s { background: rgba(255,255,255,240); border: 1px solid rgba(200,200,200,100); border-radius: 12px; }")
        cl = QVBoxLayout(c)
        cl.setContentsMargins(14, 12, 14, 12)
        cl.setSpacing(10)
        h = QLabel("Settings")
        h.setStyleSheet("color: #1c1c1e; font-size: 13px; font-weight: 600; font-family: 'SF Pro Text', -apple-system, sans-serif; background: transparent;")
        cl.addWidget(h)

        r1 = QHBoxLayout()
        l1 = QLabel("Opacity")
        l1.setStyleSheet("color: #3c3c43; font-size: 12px; font-family: 'SF Pro Text', -apple-system, sans-serif; background: transparent;")
        r1.addWidget(l1)
        self.os = QSlider(Qt.Horizontal)
        self.os.setRange(30, 100)
        self.os.setValue(self.cfg.get("opacity", 95))
        self.os.setFixedWidth(100)
        self.os.setStyleSheet("QSlider::groove:horizontal { background: #e5e5ea; height: 4px; border-radius: 2px; } QSlider::handle:horizontal { background: #007aff; width: 16px; height: 16px; margin: -6px 0; border-radius: 8px; }")
        self.os.valueChanged.connect(lambda v: self._set("opacity", v))
        r1.addWidget(self.os)
        cl.addLayout(r1)

        self.tc = QCheckBox("Always on Top")
        self.tc.setChecked(self.cfg.get("always_on_top", True))
        self.tc.setStyleSheet("QCheckBox { color: #3c3c43; font-size: 12px; font-family: 'SF Pro Text', -apple-system, sans-serif; background: transparent; spacing: 6px; } QCheckBox::indicator { width: 16px; height: 16px; border-radius: 4px; border: 1px solid #c7c7cc; background: white; } QCheckBox::indicator:checked { background: #007aff; border-color: #007aff; }")
        self.tc.stateChanged.connect(lambda s: self._set("always_on_top", s == Qt.Checked))
        cl.addWidget(self.tc)

        r2 = QHBoxLayout()
        l2 = QLabel("Width")
        l2.setStyleSheet("color: #3c3c43; font-size: 12px; font-family: 'SF Pro Text', -apple-system, sans-serif; background: transparent;")
        r2.addWidget(l2)
        self.ws = QSlider(Qt.Horizontal)
        self.ws.setRange(180, 400)
        self.ws.setValue(self.cfg.get("panel_width", 240))
        self.ws.setFixedWidth(100)
        self.ws.setStyleSheet("QSlider::groove:horizontal { background: #e5e5ea; height: 4px; border-radius: 2px; } QSlider::handle:horizontal { background: #007aff; width: 16px; height: 16px; margin: -6px 0; border-radius: 8px; }")
        self.ws.valueChanged.connect(lambda v: self._set("panel_width", v))
        r2.addWidget(self.ws)
        cl.addLayout(r2)

        self.cc = QCheckBox("Click Through")
        self.cc.setChecked(self.cfg.get("click_through", False))
        self.cc.setStyleSheet("QCheckBox { color: #3c3c43; font-size: 12px; font-family: 'SF Pro Text', -apple-system, sans-serif; background: transparent; spacing: 6px; } QCheckBox::indicator { width: 16px; height: 16px; border-radius: 4px; border: 1px solid #c7c7cc; background: white; } QCheckBox::indicator:checked { background: #007aff; border-color: #007aff; }")
        self.cc.stateChanged.connect(lambda s: self._set("click_through", s == Qt.Checked))
        cl.addWidget(self.cc)

        self.setStyleSheet("background: transparent;")
        outer.addWidget(c)

    def _set(self, key, val):
        self.cfg[key] = val
        save_config(self.cfg)
        if not self.pp: return
        if key == "opacity": self.pp.setWindowOpacity(val / 100)
        elif key == "always_on_top":
            flags = Qt.FramelessWindowHint | Qt.Tool
            if val: flags |= Qt.WindowStaysOnTopHint
            was = self.pp.isVisible()
            self.pp.setWindowFlags(flags)
            if was: self.pp.show()
        elif key == "panel_width":
            self.pp.setFixedWidth(val)
            self.pp.adjustSize()
            s = QApplication.primaryScreen().geometry()
            self.pp.move(s.width() - self.pp.width() - 20, s.height() // 2 - self.pp.height() // 2)
        elif key == "click_through":
            import ctypes
            hwnd = int(self.pp.winId())
            ex = ctypes.windll.user32.GetWindowLongW(hwnd, -20)
            if val: ex |= 0x00000020
            else: ex &= ~0x00000020
            ctypes.windll.user32.SetWindowLongW(hwnd, -20, ex)

    def paintEvent(self, event):
        QPainter(self).end()


class StatusPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.drag_pos = None
        self.rows = {}
        self.settings_panel = None
        self.cfg = load_config()
        self.init_ui()
        self.init_tray()
        STATUS_DIR.mkdir(parents=True, exist_ok=True)
        self.watcher = QFileSystemWatcher([str(STATUS_DIR)])
        self.watcher.directoryChanged.connect(self.scan)
        self.watcher.fileChanged.connect(self.scan)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.scan)
        self.timer.start(1000)

        self.scan()

    def init_ui(self):
        self.setWindowTitle("AI Status")
        flags = Qt.FramelessWindowHint | Qt.Tool
        if self.cfg.get("always_on_top", True): flags |= Qt.WindowStaysOnTopHint
        self.setWindowFlags(flags)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedWidth(self.cfg.get("panel_width", 240))
        self.setWindowOpacity(self.cfg.get("opacity", 95) / 100)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        c = QWidget()
        c.setObjectName("g")
        c.setStyleSheet("#g { background: rgba(255,255,255,230); border: 1px solid rgba(200,200,200,100); border-radius: 14px; }")
        cl = QVBoxLayout(c)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.setSpacing(0)

        hd = QWidget()
        hd.setFixedHeight(36)
        hl = QHBoxLayout(hd)
        hl.setContentsMargins(14, 0, 8, 0)
        t = QLabel("AI Status")
        t.setStyleSheet("color: #1c1c1e; font-size: 12px; font-weight: 600; font-family: 'SF Pro Text', -apple-system, 'Microsoft YaHei', sans-serif; background: transparent;")
        hl.addWidget(t)
        hl.addStretch()
        sb = QPushButton("\u2699")
        sb.setFixedSize(24, 24)
        sb.setCursor(Qt.PointingHandCursor)
        sb.setStyleSheet("QPushButton { background: transparent; border: none; color: #8e8e93; font-size: 16px; border-radius: 12px; } QPushButton:hover { background: rgba(0,0,0,0.06); }")
        sb.clicked.connect(self.toggle_settings)
        hl.addWidget(sb)
        self.indicator = QLabel()
        self.indicator.setFixedSize(8, 8)
        self.indicator.setStyleSheet("background: #34C759; border-radius: 4px;")
        hl.addWidget(self.indicator)
        cl.addWidget(hd)

        sep = QWidget()
        sep.setFixedHeight(1)
        sep.setStyleSheet("background: rgba(0,0,0,0.06);")
        cl.addWidget(sep)

        self.agents_layout = QVBoxLayout()
        self.agents_layout.setContentsMargins(0, 4, 0, 4)
        self.agents_layout.setSpacing(0)
        cl.addLayout(self.agents_layout)

        self.empty_label = QLabel("No active agents")
        self.empty_label.setAlignment(Qt.AlignCenter)
        self.empty_label.setStyleSheet("color: #aeaeb2; font-size: 12px; font-family: 'SF Pro Text', -apple-system, 'Microsoft YaHei', sans-serif; padding: 20px; background: transparent;")
        cl.addWidget(self.empty_label)

        outer.addWidget(c)
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(30)
        shadow.setOffset(0, 6)
        shadow.setColor(QColor(0, 0, 0, 30))
        c.setGraphicsEffect(shadow)

    def toggle_settings(self):
        if self.settings_panel and self.settings_panel.isVisible():
            self.settings_panel.hide()
            return
        self.settings_panel = SettingsPanel(self)
        self.settings_panel.move(self.x() - self.settings_panel.width() - 10, self.y())
        self.settings_panel.show()

    def scan(self):
        statuses = read_all_statuses()
        current = set(statuses.keys())
        for name in list(self.rows.keys()):
            if name not in current:
                row = self.rows.pop(name)
                self.agents_layout.removeWidget(row)
                row.deleteLater()
        for name, info in statuses.items():
            display = DISPLAY_NAMES.get(name, name)
            if name not in self.rows:
                self.rows[name] = AgentRow(name, display)
                self.agents_layout.addWidget(self.rows[name])
            self.rows[name].update_state(info["state"], info.get("message", ""))
        has_active = any(s["state"] == "running" for s in statuses.values())
        self.empty_label.setVisible(len(statuses) == 0)
        self.indicator.setStyleSheet("background: #FF3B30; border-radius: 4px;" if has_active else "background: #34C759; border-radius: 4px;")
        self.adjustSize()
        s = QApplication.primaryScreen().geometry()
        self.move(s.width() - self.width() - 20, s.height() // 2 - self.height() // 2)

    def init_tray(self):
        self.tray = QSystemTrayIcon(self)
        self.tray.setIcon(self.style().standardIcon(self.style().SP_ComputerIcon))
        self.tray.setToolTip("AI Status")
        menu = QMenu()
        show_a = QAction("Show", self)
        show_a.triggered.connect(lambda: (self.show(), self.activateWindow()))
        menu.addAction(show_a)
        menu.addSeparator()
        reset_a = QAction("Reset All", self)
        reset_a.triggered.connect(self._reset)
        menu.addAction(reset_a)
        quit_a = QAction("Quit", self)
        quit_a.triggered.connect(QApplication.quit)
        menu.addAction(quit_a)
        self.tray.setContextMenu(menu)
        self.tray.activated.connect(lambda r: (self.show(), self.activateWindow()) if r == QSystemTrayIcon.DoubleClick else None)
        self.tray.show()

    def _reset(self):
        if STATUS_DIR.exists():
            for f in STATUS_DIR.glob("*.json"):
                f.unlink()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton: self.drag_pos = e.globalPos() - self.frameGeometry().topLeft()
    def mouseMoveEvent(self, e):
        if self.drag_pos and e.buttons() == Qt.LeftButton: self.move(e.globalPos() - self.drag_pos)
    def mouseReleaseEvent(self, e): self.drag_pos = None
    def closeEvent(self, e): e.ignore(); self.hide()


def main():
    STATUS_DIR.mkdir(parents=True, exist_ok=True)
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    w = StatusPanel()
    w.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
