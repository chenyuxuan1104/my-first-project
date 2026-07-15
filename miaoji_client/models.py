from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class Cat:
    id: int
    name: str
    nickname: str = ""
    color: str = ""
    personality: str = ""
    speed: float = 1.0
    status: str = "未知"
    region: str = "未知区域"
    x: float = 0.0
    y: float = 0.0
    photo_url: str = ""
    favorite: bool = False

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> "Cat":
        return cls(
            id=int(data.get("id", 0)),
            name=str(data.get("name", "未命名")),
            nickname=str(data.get("nickname", "")),
            color=str(data.get("color", "")),
            personality=str(data.get("personality", "")),
            speed=float(data.get("speed", 1.0) or 1.0),
            status=str(data.get("status", "未知")),
            region=str(data.get("region", data.get("area", "未知区域"))),
            x=float(data.get("x", data.get("position", {}).get("x", 0.0)) or 0.0),
            y=float(data.get("y", data.get("position", {}).get("y", 0.0)) or 0.0),
            photo_url=str(data.get("photo_url", data.get("avatar", ""))),
            favorite=bool(data.get("favorite", False)),
        )


@dataclass(slots=True)
class SimulationState:
    running: bool = False
    speed: float = 1.0
    simulated_time: str = "09:00"
    cats: list[Cat] = field(default_factory=list)
