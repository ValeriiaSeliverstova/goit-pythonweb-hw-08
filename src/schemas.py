from datetime import datetime, date
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict


class ContactModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    first_name: str = Field(..., max_length=50)
    last_name: str = Field(..., max_length=50)
    email: str = Field(..., max_length=255)
    phone: str = Field(..., max_length=50)
    birthday: Optional[datetime]
    extra_info: Optional[str]


class ContactCreate(ContactModel):
    """Для створення: всі поля як у базовій, без id/дат."""

    pass


class ContactUpdate(ContactModel):
    first_name: Optional[str] = Field(None, max_length=50)
    last_name: Optional[str] = Field(None, max_length=50)
    email: Optional[str] = Field(None, max_length=255)
    phone: Optional[str] = Field(None, max_length=50)
    birthday: Optional[date] = None
    extra_info: Optional[str] = None
    done: bool


class ContactResponse(ContactModel):
    id: int
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)
