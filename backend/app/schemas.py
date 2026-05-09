from datetime import datetime
from typing import Literal

from pydantic import BaseModel


ReminderChannel = Literal["sms", "email", "phone_call"]


class AppointmentOut(BaseModel):
    id: int
    patient_id: int
    patient_name: str
    age: int
    appointment_type: str
    scheduled_for: datetime
    status: str
    channel: ReminderChannel | None
    draft_message: str | None
    approved_message: str | None
    dispatched_at: datetime | None


class GenerateQueueRequest(BaseModel):
    appointment_ids: list[int]


class ReviewUpdateRequest(BaseModel):
    channel: ReminderChannel
    approved_message: str


class SeedResponse(BaseModel):
    message: str
