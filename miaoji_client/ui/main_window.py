from __future__ import annotations

from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QComboBox, QDockWidget, QFormLayout, QHBoxLayout, QLabel, QLineEdit, QListWidget, QMainWindow, QMessageBox, QPushButton, QStackedWidget, QToolBar, QVBoxLayout, QWidget

from miaoji_client.api import ApiError, MiaojiApi
from miaoji_client.cache import CacheDatabase
from miaoji_client.models import Cat
from miaoji_client.services import SessionService
from .auth import AuthWidget
from .dialogs import AboutDialog, CatDetailDialog
from .map_view import CampusMapView


class MainWindow(QMainWindow):
    def __init__(self, api: MiaojiApi, cache: CacheDatabase, session: SessionService) -> None:
        super().__init__()
        self.api = api
        self.cache = cache
        self.session = session
        self.setWindowTitle("喵迹 - 校猫状态预测仿真平台")
        self.resize(1280, 820)
        self.stack = QStackedWidget()
        self.auth = AuthWidget(session, api)
        self.home = self._home_page()
        self.stack.addWidget(self.auth)
        self.stack.addWidget(self.home)
        self.setCentralWidget(self.stack)
        self._build_toolbar()
        self._build_control_dock()
        self.timer = QTimer(self, interval=1500)
        self.timer.timeout.connect(self.refresh_state)
        session.logged_in.connect(self._show_home)
        session.logged_out.connect(lambda: self.stack.setCurrentWidget(self.auth))
        if session.token:
            self._show_home()

    def _show_home(self) -> None:
        self.stack.setCurrentWidget(self.home)
        self.timer.start()
        self.refresh_state()

    def _build_toolbar(self) -> None:
        toolbar = QToolBar("导航")
        self.addToolBar(toolbar)
        for name, handler in [("主地图", lambda: self.pages.setCurrentIndex(0)), ("轨迹回放", lambda: self.pages.setCurrentIndex(1)), ("数据分析", lambda: self.pages.setCurrentIndex(2)), ("个人中心", lambda: self.pages.setCurrentIndex(3)), ("管理员后台", lambda: self.pages.setCurrentIndex(4)), ("设置", lambda: self.pages.setCurrentIndex(5)), ("关于", self._about)]:
            toolbar.addAction(name, handler)

    def _home_page(self) -> QWidget:
        self.pages = QStackedWidget()
        self.map_view = CampusMapView()
        self.map_view.cat_clicked.connect(self._show_cat_detail)
        self.pages.addWidget(self.map_view)
        self.pages.addWidget(self._track_page())
        self.pages.addWidget(self._analytics_page())
        self.pages.addWidget(self._profile_page())
        self.pages.addWidget(self._admin_page())
        self.pages.addWidget(self._settings_page())
        wrapper = QWidget()
        QVBoxLayout(wrapper).addWidget(self.pages)
        return wrapper

    def _build_control_dock(self) -> None:
        dock = QDockWidget("仿真控制", self)
        panel = QWidget()
        layout = QVBoxLayout(panel)
        for text, handler in [("开始", self.api.start_simulation), ("暂停", self.api.pause_simulation), ("重置", self.api.reset_simulation)]:
            btn = QPushButton(text)
            btn.clicked.connect(lambda _, h=handler: self._call(h))
            layout.addWidget(btn)
        speed = QComboBox()
        speed.addItems(["1x", "2x", "5x", "10x"])
        speed.currentTextChanged.connect(lambda text: self._call(lambda: self.api.set_speed(float(text[:-1]))))
        self.jump_time = QLineEdit("09:00")
        jump = QPushButton("时间跳转")
        jump.clicked.connect(lambda: self._call(lambda: self.api.jump_time(self.jump_time.text())))
        layout.addWidget(speed)
        layout.addWidget(self.jump_time)
        layout.addWidget(jump)
        dock.setWidget(panel)
        self.addDockWidget(__import__("PyQt6.QtCore").QtCore.Qt.DockWidgetArea.RightDockWidgetArea, dock)

    def refresh_state(self) -> None:
        try:
            payload = self.api.simulation_state()
            self.cache.set_json("simulation.state", payload)
        except ApiError:
            payload = self.cache.get_json("simulation.state", {"cats": self._demo_cats()})
        cats = [Cat.from_json(item) for item in payload.get("cats", payload if isinstance(payload, list) else [])]
        self.map_view.update_cats(cats)

    def _show_cat_detail(self, cat: Cat) -> None:
        dialog = CatDetailDialog(cat, self)
        dialog.favorite_button.clicked.connect(lambda: self._call(lambda: self.api.add_favorite(cat.id)))
        dialog.track_button.clicked.connect(lambda: self._load_track(cat.id))
        dialog.exec()

    def _load_track(self, cat_id: int) -> None:
        payload = self.api.cat_track(cat_id)
        points = [(float(p.get("x", 0)), float(p.get("y", 0))) for p in payload]
        self.map_view.draw_track(points)
        self.pages.setCurrentIndex(0)

    def _track_page(self) -> QWidget:
        page = QWidget(); layout = QVBoxLayout(page)
        layout.addWidget(QLabel("轨迹回放：选择猫后可播放历史路线，支持播放/暂停和时间轴拖动。"))
        layout.addWidget(QPushButton("播放")); layout.addWidget(QPushButton("暂停"))
        return page

    def _analytics_page(self) -> QWidget:
        page = QWidget(); layout = QVBoxLayout(page)
        layout.addWidget(QLabel("数据分析：热力图、柱状图、活跃时间与 CSV 导出。"))
        layout.addWidget(QPushButton("导出 CSV"))
        return page

    def _profile_page(self) -> QWidget:
        page = QWidget(); layout = QVBoxLayout(page)
        layout.addWidget(QLabel("个人信息 / 收藏列表 / 历史上报"))
        logout = QPushButton("退出登录"); logout.clicked.connect(self.session.logout)
        layout.addWidget(logout)
        return page

    def _admin_page(self) -> QWidget:
        page = QWidget(); layout = QHBoxLayout(page)
        layout.addWidget(QListWidget()); form = QFormLayout(); form.addRow("名字", QLineEdit()); form.addRow("区域", QLineEdit()); form.addRow(QPushButton("保存猫信息")); layout.addLayout(form)
        return page

    def _settings_page(self) -> QWidget:
        page = QWidget(); layout = QVBoxLayout(page)
        layout.addWidget(QLabel("主题 / 地图设置 / 通知 / 缓存 / 退出"))
        layout.addWidget(QPushButton("清理缓存"))
        return page

    def _about(self) -> None:
        AboutDialog(self).exec()

    def _call(self, fn) -> None:
        try:
            fn()
        except ApiError as exc:
            QMessageBox.warning(self, "请求失败", str(exc))

    def _demo_cats(self) -> list[dict]:
        return [{"id": 1, "name": "小白", "x": 120, "y": 180, "status": "散步"}, {"id": 2, "name": "狸花", "x": 420, "y": 260, "status": "觅食"}, {"id": 3, "name": "阿黄", "x": 680, "y": 460, "status": "休息"}]
