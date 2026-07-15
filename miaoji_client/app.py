from __future__ import annotations

import sys

from PyQt6.QtWidgets import QApplication

from miaoji_client.api import ApiClient, MiaojiApi
from miaoji_client.cache import CacheDatabase
from miaoji_client.services import SessionService
from miaoji_client.ui import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    api_client = ApiClient()
    api = MiaojiApi(api_client)
    cache = CacheDatabase()
    session = SessionService(api, cache)
    window = MainWindow(api, cache, session)
    window.show()
    return app.exec()
