from __future__ import annotations

from PyQt6.QtWidgets import QDialog, QFormLayout, QLabel, QPushButton, QVBoxLayout

from miaoji_client.models import Cat


class CatDetailDialog(QDialog):
    def __init__(self, cat: Cat, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle(f"猫咪详情 - {cat.name}")
        layout = QVBoxLayout(self)
        avatar = QLabel("🐈")
        avatar.setStyleSheet("font-size: 48px;")
        layout.addWidget(avatar)
        form = QFormLayout()
        for label, value in [
            ("名字", cat.name), ("昵称", cat.nickname), ("颜色", cat.color),
            ("性格", cat.personality), ("速度", str(cat.speed)), ("当前状态", cat.status), ("区域", cat.region),
        ]:
            form.addRow(label, QLabel(value or "-"))
        layout.addLayout(form)
        self.favorite_button = QPushButton("取消收藏" if cat.favorite else "收藏")
        self.track_button = QPushButton("查看轨迹")
        layout.addWidget(self.favorite_button)
        layout.addWidget(self.track_button)


class AboutDialog(QDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("关于喵迹")
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("喵迹——北交大校猫状态预测仿真平台"))
        layout.addWidget(QLabel("学校：北京交通大学"))
        layout.addWidget(QLabel("版本：0.1.0"))
        layout.addWidget(QLabel("GitHub：请在设置中配置项目地址"))
