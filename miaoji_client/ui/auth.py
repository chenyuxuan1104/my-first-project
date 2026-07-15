from __future__ import annotations

from PyQt6.QtWidgets import QFormLayout, QLineEdit, QMessageBox, QPushButton, QTabWidget, QVBoxLayout, QWidget

from miaoji_client.api import ApiError, MiaojiApi
from miaoji_client.services import SessionService


class AuthWidget(QWidget):
    def __init__(self, session: SessionService, api: MiaojiApi) -> None:
        super().__init__()
        self.session = session
        self.api = api
        tabs = QTabWidget(self)
        tabs.addTab(self._login_page(), "登录")
        tabs.addTab(self._register_page(), "注册")
        layout = QVBoxLayout(self)
        layout.addWidget(tabs)

    def _login_page(self) -> QWidget:
        page = QWidget()
        form = QFormLayout(page)
        self.username = QLineEdit()
        self.password = QLineEdit(echoMode=QLineEdit.EchoMode.Password)
        button = QPushButton("登录")
        button.clicked.connect(self._login)
        form.addRow("用户名", self.username)
        form.addRow("密码", self.password)
        form.addRow(button)
        return page

    def _register_page(self) -> QWidget:
        page = QWidget()
        form = QFormLayout(page)
        self.reg_username = QLineEdit()
        self.reg_password = QLineEdit(echoMode=QLineEdit.EchoMode.Password)
        self.reg_email = QLineEdit()
        button = QPushButton("注册")
        button.clicked.connect(self._register)
        form.addRow("用户名", self.reg_username)
        form.addRow("密码", self.reg_password)
        form.addRow("邮箱", self.reg_email)
        form.addRow(button)
        return page

    def _login(self) -> None:
        try:
            self.session.login(self.username.text(), self.password.text())
        except ApiError as exc:
            QMessageBox.warning(self, "登录失败", str(exc))

    def _register(self) -> None:
        try:
            self.api.register(self.reg_username.text(), self.reg_password.text(), self.reg_email.text())
            QMessageBox.information(self, "注册成功", "请返回登录页登录。")
        except ApiError as exc:
            QMessageBox.warning(self, "注册失败", str(exc))
