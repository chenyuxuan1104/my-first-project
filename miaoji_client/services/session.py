from __future__ import annotations

from PyQt6.QtCore import QObject, pyqtSignal

from miaoji_client.api import MiaojiApi
from miaoji_client.cache import CacheDatabase


class SessionService(QObject):
    logged_in = pyqtSignal()
    logged_out = pyqtSignal()

    def __init__(self, api: MiaojiApi, cache: CacheDatabase) -> None:
        super().__init__()
        self.api = api
        self.cache = cache
        self.token = self.cache.get_json("auth.token")
        self.user = self.cache.get_json("auth.user", {})
        self.api.client.set_token(self.token)

    def login(self, username: str, password: str) -> None:
        payload = self.api.login(username, password)
        self.token = payload.get("token") or payload.get("access_token")
        self.user = payload.get("user", {"username": username})
        self.cache.set_json("auth.token", self.token)
        self.cache.set_json("auth.user", self.user)
        self.api.client.set_token(self.token)
        self.logged_in.emit()

    def logout(self) -> None:
        self.token = None
        self.user = {}
        self.cache.set_json("auth.token", None)
        self.cache.set_json("auth.user", {})
        self.api.client.set_token(None)
        self.logged_out.emit()
