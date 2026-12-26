
import json
import os
from typing import Any

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field


# Обработка бизнес-ошибок
class BusinessError(Exception):
    def __init__(self, status_code: int, code: str):
        self.status_code = status_code
        self.code = code
        super().__init__(code)


# Класс бизнес-логики
class ReservationService:

    def __init__(self, initial_stock: dict[str, int]):
        self.available = dict(initial_stock)
        self.active: dict[str, dict[str, Any]] = {}
        self.used_ids: set[str] = set()

    # Создание резерва
    def create_reservation(self, reservation_id: str, sku: str, quantity: int):
        if reservation_id in self.used_ids:
            raise BusinessError(409, "duplicate_id")

        if sku not in self.available:
            raise BusinessError(404, "unknown_sku")

        if quantity < 1:
            raise BusinessError(422, "invalid_quantity")

        if self.available[sku] < quantity:
            raise BusinessError(409, "insufficient_stock")

        self.available[sku] -= quantity

        self.active[reservation_id] = {
            "sku": sku,
            "quantity": quantity
        }

        self.used_ids.add(reservation_id)

        return {"id": reservation_id}

    # Отмена резерва
    def cancel_reservation(self, reservation_id: str):
        reservation = self.active.pop(reservation_id, None)

        if reservation is None:
            raise BusinessError(404, "not_active")

        self.available[reservation["sku"]] += reservation["quantity"]

    # Получение состояния магазина
    def get_state(self):
        return {
            "available": dict(sorted(self.available.items())),
            "active_ids": sorted(self.active.keys())
        }


# Модель входящего запроса
class ReservationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(pattern=r"^[A-Za-z0-9_-]+$")
    sku: str = Field(pattern=r"^[A-Za-z0-9_-]+$")
    quantity: int


# Загрузка начальных данных
def load_config(config_path):
    with open(config_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    return data["stock"]


# Создание приложения
def create_app(config_path=None):
    app = FastAPI(title="Last Box API")

    path = config_path or os.getenv(
        "APP_CONFIG",
        "examples/config.json"
    )

    app.state.service = ReservationService(load_config(path))

    # Обработчик бизнес-ошибок
    @app.exception_handler(BusinessError)
    async def business_error_handler(request: Request, exc: BusinessError):
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.code}
        )

    # Создание резерва
    @app.post("/reservations", status_code=201)
    def create_reservation(data: ReservationRequest, request: Request):
        return request.app.state.service.create_reservation(
            data.id,
            data.sku,
            data.quantity
        )

    # Отмена резерва
    @app.delete("/reservations/{reservation_id}", status_code=204)
    def cancel_reservation(reservation_id: str, request: Request):
        request.app.state.service.cancel_reservation(reservation_id)
        return Response(status_code=204)

    # Просмотр состояния
    @app.get("/state")
    def get_state(request: Request):
        return request.app.state.service.get_state()

    return app


app = create_app()

THIS_IS_AN_INTENTIONAL_ERROR
