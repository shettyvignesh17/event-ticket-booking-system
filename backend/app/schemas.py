"""Request validation and response shapes."""
from datetime import datetime, timezone
from typing import Annotated
from pydantic import AwareDatetime, BaseModel, EmailStr, Field, StringConstraints

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
# strict: rejects 1.5, 2.0, "2" and true
Count = Annotated[int, Field(strict=True, ge=1, le=100000)]


class Credentials(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class EventIn(BaseModel):
    code: Text
    name: Text
    venue: Text
    category: Text
    starts_at: AwareDatetime
    price: float = Field(ge=0, le=1_000_000)
    seats: int = Field(strict=True, ge=0, le=1_000_000)

    def columns(self) -> dict:
        data = self.model_dump(exclude={"price", "starts_at"})
        data["code"] = self.code.upper()
        data["price_paise"] = round(self.price * 100)
        data["starts_at"] = self.starts_at.astimezone(timezone.utc).replace(tzinfo=None)
        return data


class BookingIn(BaseModel):
    tickets: Count


class SeatsIn(BaseModel):
    seats: Count


def iso(value: datetime) -> str:
    return value.isoformat() + "Z"


def event_out(e) -> dict:
    return {"id": e.id, "code": e.code, "name": e.name, "venue": e.venue,
            "category": e.category, "starts_at": iso(e.starts_at),
            "price": e.price_paise / 100, "seats": e.seats}
