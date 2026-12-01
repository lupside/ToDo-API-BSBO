from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class TaskBase(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    is_important: bool
    deadline_at: Optional[date] = Field(None, description='Плановый срок выполнения (дата UTC)')


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    is_important: Optional[bool] = None
    deadline_at: Optional[date] = None
    completed: Optional[bool] = None

    @field_validator('title', 'is_important', 'completed')
    @classmethod
    def reject_null(cls, value):
        if value is None:
            raise ValueError('Поле не может быть null')
        return value


class TaskResponse(TaskBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: Optional[int] = None
    is_urgent: bool
    quadrant: str
    completed: bool
    created_at: datetime
    completed_at: Optional[datetime] = None
    days_remaining: Optional[int]
    status_message: str


class DeadlineStats(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    title: str
    description: Optional[str]
    created_at: datetime
    days_remaining: Optional[int]


class TimingStatsResponse(BaseModel):
    completed_on_time: int = Field(..., description='Завершены в срок')
    completed_late: int = Field(..., description='Завершены с нарушением срока')
    on_plan_pending: int = Field(..., description='В работе, срок не нарушен')
    overtime_pending: int = Field(..., description='Просроченные незавершенные задачи')
