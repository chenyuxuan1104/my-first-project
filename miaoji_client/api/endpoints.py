from __future__ import annotations

from typing import Any

from .client import ApiClient


class MiaojiApi:
    def __init__(self, client: ApiClient) -> None:
        self.client = client

    def login(self, username: str, password: str) -> Any:
        return self.client.post("/api/auth/login", json={"username": username, "password": password})

    def register(self, username: str, password: str, email: str) -> Any:
        return self.client.post("/api/auth/register", json={"username": username, "password": password, "email": email})

    def cats(self) -> Any:
        return self.client.get("/api/cats")

    def cat(self, cat_id: int) -> Any:
        return self.client.get(f"/api/cats/{cat_id}")

    def regions(self) -> Any:
        return self.client.get("/api/regions")

    def simulation_state(self) -> Any:
        return self.client.get("/api/simulation/state")

    def start_simulation(self) -> Any:
        return self.client.post("/api/simulation/start")

    def pause_simulation(self) -> Any:
        return self.client.post("/api/simulation/pause")

    def reset_simulation(self) -> Any:
        return self.client.post("/api/simulation/reset")

    def set_speed(self, speed: float) -> Any:
        return self.client.post("/api/simulation/speed", json={"speed": speed})

    def jump_time(self, time_text: str) -> Any:
        return self.client.post("/api/simulation/jump", json={"time": time_text})

    def cat_track(self, cat_id: int) -> Any:
        return self.client.get(f"/api/simulation/cats/{cat_id}/track")

    def me(self) -> Any:
        return self.client.get("/api/users/me")

    def favorites(self) -> Any:
        return self.client.get("/api/users/favorites")

    def add_favorite(self, cat_id: int) -> Any:
        return self.client.post("/api/users/favorites", json={"cat_id": cat_id})

    def remove_favorite(self, cat_id: int) -> Any:
        return self.client.delete(f"/api/users/favorites/{cat_id}")

    def report(self, payload: dict[str, Any]) -> Any:
        return self.client.post("/api/reports", json=payload)

    def heatmap(self) -> Any:
        return self.client.get("/api/analytics/heatmap")

    def export_csv(self) -> Any:
        return self.client.get("/api/analytics/export")
