import sys
import json
import time
import ctypes
from pathlib import Path
from PyQt5.QtWidgets import (QApplication, QWidget, QHBoxLayout, QVBoxLayout, QLabel,
                              QSystemTrayIcon, QMenu, QAction, QGraphicsDropShadowEffect,
                              QSlider, QPushButton, QCheckBox)
from PyQt5.QtCore import Qt, QTimer, QFileSystemWatcher
from PyQt5.QtGui import QColor, QPainter, QBrush, QRadialGradient

GWL_EXSTYLE = -20
WS_EX_TRANSPARENT = 0x00000020
WS_EX_LAYERED = 0x00080000

BASE_DIR = Path.home() / ".ai-status-light"
STATUS_DIR = BASE_DIR / "status"
CONFIG_FILE = BASE_DIR / "config.json"

KNOWN_AGENTS = [
    {"name": "mimo",      "display": "MiMo Code"},
    {"name": "hermes",    "display": "Hermes"},
    {"name": "codex",     "display": "Codex"},
    {"name": "claude",    "display": "Claude"},
    {"name": "copilot",   "display": "GitHub Copilot"},
    {"name": "cursor",    "display": "Cursor"},
    {"name": "windsurf",  "display": "Windsurf"},
    {"name": "aider",     "display": "Aider"},
    {"name": "bolt",      "display": "Bolt"},
    {"name": "cline",     "display": "Cline"},
    {"name": "roo",       "display": "Roo Code"},
    {"name": "continue",  "display": "Continue"},
    {"name": "cody",      "display": "Cody"},
    {"name": "devin",     "display": "Devin"},
    {"name": "openhands", "display": "OpenHands"},
    {"name": "junie",     "display": "Junie"},
    {"name": "tabnine",   "display": "Tabnine"},
    {"name": "amazonq",   "display": "Amazon Q"},
]

STATES = {
    "running": {"color": "#FF3B30", "label": "Running"},
    "waiting": {"color": "#FF9500", "label": "Waiting"},
    "done":    {"color": "#34C759", "label": "Done"},
    "error":   {"color": "#FF2D55", "label": "Error"},
}

DEFAULT_CONFIG = {
    "opacity": 95,
    "always_on_top": True,
    "panel_width": 240,
    "click_through": False,
}


def load_config():
    if CONFIG_FILE.exists():
        try:
            return json.loads(CONFIG_FILE.read_text("utf-8"))
        except:
            pass
    return dict(DEFAULT_CONFIG)


def save_config(cfg):
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(cfg, indent=2), encoding="utf-8")


def read_status(name):
    f = STATUS_DIR / f"{name}.json"
    if f.exists():
        try:
            d = json.loads(f.read_text("utf-8"))
            return d.get("state"), d.get("message", "")
        except:
            pass
    return None, None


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
        self.name_label.setStyleSheet(
            "color: #1c1c1e; font-size: 13px; font-weight: 500;"
            "font-family: 'SF Pro Text', -apple-system, 'Microsoft YaHei', sans-serif;"
            "background: transparent;")
        text_layout.addWidget(self.name_label)

        self.status_label = QLabel("")
        self.status_label.setStyleSheet(
            "color: #8e8e93; font-size: 11px;"
            "font-family: 'SF Pro Text', -apple-system, 'Microsoft YaHei', sans-serif;"
            "background: transparent;")
        text_layout.addWidget(self.status_label)

        layout.addLayout(text_layout, stretch=1)

    def update_state(self, state, message=""):
        info = STATES.get(state, STATES["running"])
        self.dot.set_state(state)
        label = info["label"]
        if message:
            label += f" - {message}"
        self.status_label.setText(label)
        self.status_label.setStyleSheet(
            f"color: {info['color']}; font-size: 11px; font-weight: 500;"
            f"font-family: 'SF Pro Text', -apple-system, 'Microsoft YaHei', sans-serif;"
            f"background: transparent;")


class SettingsPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_panel = parent
        self.cfg = load_config()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedWidth(220)
        self.init_ui()

    def init_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        container = QWidget()
        container.setObjectName("settings")
        container.setStyleSheet(
            "#settings { background: rgba(255,255,255,240);"
            "border: 1px solid rgba(200,200,200,100); border-radius: 12px; }")

        cl = QVBoxLayout(container)
        cl.setContentsMargins(14, 12, 14, 12)
        cl.setSpacing(10)

        header = QLabel("Settings")
        header.setStyleSheet(
            "color: #1c1c1e; font-size: 13px; font-weight: 600;"
            "font-family: 'SF Pro Text', -apple-system, sans-serif;"
            "background: transparent;")
        cl.addWidget(header)

        opacity_row = QHBoxLayout()
        opacity_row.setSpacing(8)
        lbl = QLabel("Opacity")
        lbl.setStyleSheet(
            "color: #3c3c43; font-size: 12px;"
            "font-family: 'SF Pro Text', -apple-system, sans-serif;"
            "background: transparent;")
        opacity_row.addWidget(lbl)
        self.opacity_slider = QSlider(Qt.Horizontal)
        self.opacity_slider.setRange(30, 100)
        self.opacity_slider.setValue(self.cfg.get("opacity", 95))
        self.opacity_slider.setFixedWidth(100)
        self.opacity_slider.setStyleSheet(
            "QSlider::groove:horizontal { background: #e5e5ea; height: 4px; border-radius: 2px; }"
            "QSlider::handle:horizontal { background: #007aff; width: 16px; height: 16px;"
            "margin: -6px 0; border-radius: 8px; }")
        self.opacity_slider.valueChanged.connect(self.on_opacity)
        opacity_row.addWidget(self.opacity_slider)
        cl.addLayout(opacity_row)

        self.top_check = QCheckBox("Always on Top")
        self.top_check.setChecked(self.cfg.get("always_on_top", True))
        self.top_check.setStyleSheet(
            "QCheckBox { color: #3c3c43; font-size: 12px;"
            "font-family: 'SF Pro Text', -apple-system, sans-serif;"
            "background: transparent; spacing: 6px; }"
            "QCheckBox::indicator { width: 16px; height: 16px; border-radius: 4px;"
            "border: 1px solid #c7c7cc; background: white; }"
            "QCheckBox::indicator:checked { background: #007aff; border-color: #007aff; }")
        self.top_check.stateChanged.connect(self.on_top)
        cl.addWidget(self.top_check)

        size_row = QHBoxLayout()
        size_row.setSpacing(8)
        size_lbl = QLabel("Width")
        size_lbl.setStyleSheet(
            "color: #3c3c43; font-size: 12px;"
            "font-family: 'SF Pro Text', -apple-system, sans-serif;"
            "background: transparent;")
        size_row.addWidget(size_lbl)
        self.size_slider = QSlider(Qt.Horizontal)
        self.size_slider.setRange(180, 400)
        self.size_slider.setValue(self.cfg.get("panel_width", 240))
        self.size_slider.setFixedWidth(100)
        self.size_slider.setStyleSheet(
            "QSlider::groove:horizontal { background: #e5e5ea; height: 4px; border-radius: 2px; }"
            "QSlider::handle:horizontal { background: #007aff; width: 16px; height: 16px;"
            "margin: -6px 0; border-radius: 8px; }")
        self.size_slider.valueChanged.connect(self.on_size)
        size_row.addWidget(self.size_slider)
        cl.addLayout(size_row)

        self.click_check = QCheckBox("Click Through")
        self.click_check.setChecked(self.cfg.get("click_through", False))
        self.click_check.setStyleSheet(
            "QCheckBox { color: #3c3c43; font-size: 12px;"
            "font-family: 'SF Pro Text', -apple-system, sans-serif;"
            "background: transparent; spacing: 6px; }"
            "QCheckBox::indicator { width: 16px; height: 16px; border-radius: 4px;"
            "border: 1px solid #c7c7cc; background: white; }"
            "QCheckBox::indicator:checked { background: #007aff; border-color: #007aff; }")
        self.click_check.stateChanged.connect(self.on_click_through)
        cl.addWidget(self.click_check)

        self.setStyleSheet("background: transparent;")

        outer.addWidget(container)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setOffset(0, 4)
        shadow.setColor(QColor(0, 0, 0, 25))
        container.setGraphicsEffect(shadow)

    def on_opacity(self, val):
        self.cfg["opacity"] = val
        save_config(self.cfg)
        if self.parent_panel:
            self.parent_panel.setWindowOpacity(val / 100)

    def on_top(self, state):
        flags = Qt.FramelessWindowHint | Qt.Tool
        if state == Qt.Checked:
            flags |= Qt.WindowStaysOnTopHint
        self.cfg["always_on_top"] = state == Qt.Checked
        save_config(self.cfg)
        if self.parent_panel:
            was_visible = self.parent_panel.isVisible()
            self.parent_panel.setWindowFlags(flags)
            if was_visible:
                self.parent_panel.show()

    def on_size(self, val):
        self.cfg["panel_width"] = val
        save_config(self.cfg)
        if self.parent_panel:
            self.parent_panel.setFixedWidth(val)
            self.parent_panel.adjustSize()
            screen = QApplication.primaryScreen().geometry()
            self.parent_panel.move(
                screen.width() - self.parent_panel.width() - 20,
                screen.height() // 2 - self.parent_panel.height() // 2)

    def on_click_through(self, state):
        self.cfg["click_through"] = state == Qt.Checked
        save_config(self.cfg)
        if self.parent_panel:
            self.parent_panel.set_click_through(state == Qt.Checked)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.end()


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
        self.scan()

    def init_ui(self):
        self.setWindowTitle("AI Status")
        flags = Qt.FramelessWindowHint | Qt.Tool
        if self.cfg.get("always_on_top", True):
            flags |= Qt.WindowStaysOnTopHint
        self.setWindowFlags(flags)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setFixedWidth(self.cfg.get("panel_width", 240))
        self.setWindowOpacity(self.cfg.get("opacity", 95) / 100)

        if self.cfg.get("click_through", False):
            QTimer.singleShot(100, lambda: self.set_click_through(True))

        self.outer = QVBoxLayout(self)
        self.outer.setContentsMargins(0, 0, 0, 0)

        self.container = QWidget()
        self.container.setObjectName("glass")
        self.container.setStyleSheet(
            "#glass { background: rgba(255,255,255,230);"
            "border: 1px solid rgba(200,200,200,100); border-radius: 14px; }")

        cl = QVBoxLayout(self.container)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.setSpacing(0)

        header = QWidget()
        header.setFixedHeight(36)
        hl = QHBoxLayout(header)
        hl.setContentsMargins(14, 0, 8, 0)
        title = QLabel("AI Status")
        title.setStyleSheet(
            "color: #1c1c1e; font-size: 12px; font-weight: 600;"
            "font-family: 'SF Pro Text', -apple-system, 'Microsoft YaHei', sans-serif;"
            "background: transparent;")
        hl.addWidget(title)
        hl.addStretch()

        self.settings_btn = QPushButton()
        self.settings_btn.setFixedSize(24, 24)
        self.settings_btn.setCursor(Qt.PointingHandCursor)
        self.settings_btn.setStyleSheet(
            "QPushButton { background: transparent; border: none; color: #8e8e93;"
            "font-size: 16px; border-radius: 12px; }"
            "QPushButton:hover { background: rgba(0,0,0,0.06); }")
        self.settings_btn.setText("\u2699")
        self.settings_btn.clicked.connect(self.toggle_settings)
        hl.addWidget(self.settings_btn)

        self.indicator = QLabel()
        self.indicator.setFixedSize(8, 8)
        self.indicator.setStyleSheet("background: #34C759; border-radius: 4px;")
        hl.addWidget(self.indicator)
        cl.addWidget(header)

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
        self.empty_label.setStyleSheet(
            "color: #aeaeb2; font-size: 12px;"
            "font-family: 'SF Pro Text', -apple-system, 'Microsoft YaHei', sans-serif;"
            "padding: 20px; background: transparent;")
        cl.addWidget(self.empty_label)

        self.outer.addWidget(self.container)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(30)
        shadow.setOffset(0, 6)
        shadow.setColor(QColor(0, 0, 0, 30))
        self.container.setGraphicsEffect(shadow)

    def toggle_settings(self):
        if self.settings_panel and self.settings_panel.isVisible():
            self.settings_panel.hide()
            return
        self.settings_panel = SettingsPanel(self)
        x = self.x() - self.settings_panel.width() - 10
        y = self.y()
        self.settings_panel.move(x, y)
        self.settings_panel.show()

    def set_click_through(self, enabled):
        hwnd = int(self.winId())
        ex_style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        if enabled:
            ex_style |= WS_EX_TRANSPARENT | WS_EX_LAYERED
        else:
            ex_style &= ~WS_EX_TRANSPARENT
        ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, ex_style)

    def scan(self):
        active = []
        for agent in KNOWN_AGENTS:
            state, msg = read_status(agent["name"])
            if state:
                active.append({**agent, "state": state, "message": msg})

        current = {a["name"]: a for a in active}

        for name in list(self.rows.keys()):
            if name not in current:
                row = self.rows.pop(name)
                self.agents_layout.removeWidget(row)
                row.deleteLater()

        for name, agent in current.items():
            if name not in self.rows:
                self.rows[name] = AgentRow(name, agent["display"])
                self.agents_layout.addWidget(self.rows[name])
            self.rows[name].update_state(agent["state"], agent.get("message", ""))

        has_active = any(a["state"] == "running" for a in active)
        self.empty_label.setVisible(len(active) == 0)
        self.indicator.setStyleSheet(
            "background: #FF3B30; border-radius: 4px;" if has_active
            else "background: #34C759; border-radius: 4px;")

        self.adjustSize()
        screen = QApplication.primaryScreen().geometry()
        self.move(screen.width() - self.width() - 20,
                  screen.height() // 2 - self.height() // 2)

    def init_tray(self):
        self.tray = QSystemTrayIcon(self)
        self.tray.setIcon(self.style().standardIcon(self.style().SP_ComputerIcon))
        self.tray.setToolTip("AI Status")

        menu = QMenu()
        show_a = QAction("Show", self)
        show_a.triggered.connect(lambda: (self.show(), self.activateWindow()))
        menu.addAction(show_a)
        menu.addSeparator()

        for agent in KNOWN_AGENTS:
            sub = menu.addMenu(agent["display"])
            for state, info in STATES.items():
                a = QAction(info["label"], self)
                a.triggered.connect(
                    lambda checked, n=agent["name"], s=state: self.set_state(n, s))
                sub.addAction(a)

        menu.addSeparator()
        reset_a = QAction("Reset All", self)
        reset_a.triggered.connect(self.reset_all)
        menu.addAction(reset_a)
        quit_a = QAction("Quit", self)
        quit_a.triggered.connect(QApplication.quit)
        menu.addAction(quit_a)

        self.tray.setContextMenu(menu)
        self.tray.activated.connect(
            lambda r: (self.show(), self.activateWindow())
            if r == QSystemTrayIcon.DoubleClick else None)
        self.tray.show()

    def set_state(self, name, state, message=""):
        STATUS_DIR.mkdir(parents=True, exist_ok=True)
        (STATUS_DIR / f"{name}.json").write_text(
            json.dumps({"state": state, "message": message, "updated_at": time.time()}),
            encoding="utf-8")

    def reset_all(self):
        if STATUS_DIR.exists():
            for f in STATUS_DIR.glob("*.json"):
                f.unlink()

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.drag_pos = e.globalPos() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, e):
        if self.drag_pos and e.buttons() == Qt.LeftButton:
            self.move(e.globalPos() - self.drag_pos)

    def mouseReleaseEvent(self, e):
        self.drag_pos = None

    def closeEvent(self, e):
        e.ignore()
        self.hide()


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
