from sqlalchemy import Boolean, Column, Date, DateTime, ForeignKey, Integer, String, Text, case, cast
from sqlalchemy.orm import relationship
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.sql import func
from .base import Base
from utils import calculate_days_until_deadline, calculate_urgency, determine_quadrant


class Task(Base):
    __tablename__ = 'tasks'

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), index=True, nullable=True)
    owner = relationship('User', back_populates='tasks')
    title = Column(Text, nullable=False)
    description = Column(Text, nullable=True)
    is_important = Column(Boolean, nullable=False, default=False)
    deadline_at = Column(Date, nullable=True)
    _is_urgent = Column('is_urgent', Boolean, nullable=False, default=False)
    _quadrant = Column('quadrant', String(2), nullable=False)
    completed = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    @property
    def days_remaining(self):
        return calculate_days_until_deadline(self.deadline_at)

    @property
    def status_message(self) -> str:
        if self.completed:
            return 'Задача выполнена'
        days = self.days_remaining
        if days is None:
            return 'Срок не задан'
        if days < 0:
            return 'Задача просрочена'
        if days == 0:
            return 'Срок истекает сегодня'
        return f'До дедлайна: {days} дн.'

    @hybrid_property
    def is_urgent(self) -> bool:
        return calculate_urgency(self.deadline_at)

    @is_urgent.expression
    def is_urgent(cls):
        return func.coalesce(cls.deadline_at <= cast(func.timezone('UTC', func.now()), Date) + 3, False)

    @hybrid_property
    def quadrant(self) -> str:
        return determine_quadrant(self.is_important, self.is_urgent)

    @quadrant.expression
    def quadrant(cls):
        return case((cls.is_important & cls.is_urgent, 'Q1'), (cls.is_important, 'Q2'), (cls.is_urgent, 'Q3'), else_='Q4')

    def update_quadrant(self):
        self._is_urgent = self.is_urgent
        self._quadrant = self.quadrant

    def __repr__(self) -> str:
        return f"<Task(id={self.id}, title='{self.title}', quadrant='{self.quadrant}')>"

    def to_dict(self) -> dict:
        fields = ('id', 'user_id', 'title', 'description', 'is_important', 'is_urgent', 'quadrant',
                  'completed', 'created_at', 'completed_at', 'deadline_at', 'days_remaining', 'status_message')
        return {field: getattr(self, field) for field in fields}
