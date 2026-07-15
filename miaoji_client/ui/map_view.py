from __future__ import annotations

from PyQt6.QtCore import QPointF, QPropertyAnimation, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QPainter, QPen, QPixmap
from PyQt6.QtWidgets import QGraphicsEllipseItem, QGraphicsItem, QGraphicsPixmapItem, QGraphicsScene, QGraphicsTextItem, QGraphicsView

from miaoji_client.models import Cat


class CatMarker(QGraphicsEllipseItem):
    def __init__(self, cat: Cat) -> None:
        super().__init__(-10, -10, 20, 20)
        self.cat = cat
        self.setBrush(QColor("#ffb347"))
        self.setPen(QPen(QColor("#5d4037"), 2))
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
        self.label = QGraphicsTextItem(f"🐈 {cat.name}", self)
        self.label.setPos(12, -12)
        self.setPos(cat.x, cat.y)

    def animate_to(self, x: float, y: float) -> None:
        animation = QPropertyAnimation(self, b"pos")
        animation.setDuration(450)
        animation.setStartValue(self.pos())
        animation.setEndValue(QPointF(x, y))
        animation.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)
        self.cat.x = x
        self.cat.y = y


class CampusMapView(QGraphicsView):
    cat_clicked = pyqtSignal(object)

    def __init__(self, map_path: str = "assets/map.png") -> None:
        super().__init__()
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self.markers: dict[int, CatMarker] = {}
        self.track_item = None
        self._load_map(map_path)

    def _load_map(self, map_path: str) -> None:
        pixmap = QPixmap(map_path)
        if pixmap.isNull():
            self.scene.setSceneRect(0, 0, 1200, 800)
            self.scene.addText("校园地图占位图：请将 map.png 放入 assets/ 目录")
            return
        self.scene.addItem(QGraphicsPixmapItem(pixmap))
        self.scene.setSceneRect(pixmap.rect())

    def wheelEvent(self, event) -> None:  # noqa: N802
        factor = 1.15 if event.angleDelta().y() > 0 else 1 / 1.15
        self.scale(factor, factor)

    def mousePressEvent(self, event) -> None:  # noqa: N802
        item = self.itemAt(event.position().toPoint())
        marker = item if isinstance(item, CatMarker) else getattr(item, "parentItem", lambda: None)()
        if isinstance(marker, CatMarker):
            self.cat_clicked.emit(marker.cat)
            return
        super().mousePressEvent(event)

    def update_cats(self, cats: list[Cat]) -> None:
        seen = set()
        for cat in cats:
            seen.add(cat.id)
            if cat.id not in self.markers:
                marker = CatMarker(cat)
                self.scene.addItem(marker)
                self.markers[cat.id] = marker
            else:
                self.markers[cat.id].animate_to(cat.x, cat.y)
                self.markers[cat.id].cat = cat
        for cat_id in set(self.markers) - seen:
            self.scene.removeItem(self.markers.pop(cat_id))

    def draw_track(self, points: list[tuple[float, float]]) -> None:
        if self.track_item:
            self.scene.removeItem(self.track_item)
        if len(points) < 2:
            return
        path = self.scene.addPath(self._path(points), QPen(QColor("#1976d2"), 3))
        self.track_item = path

    def _path(self, points: list[tuple[float, float]]):
        from PyQt6.QtGui import QPainterPath

        path = QPainterPath(QPointF(*points[0]))
        for point in points[1:]:
            path.lineTo(QPointF(*point))
        return path
