from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, Date, DateTime, Integer, String, Text, case, cast
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.sql import func
from .base import Base


class Task(Base):
    __tablename__ = 'tasks'

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(Text, nullable=False)
    description = Column(Text, nullable=True)
    is_important = Column(Boolean, nullable=False, default=False)
    deadline_at = Column(Date, nullable=False)
    _quadrant = Column('quadrant', String(2), nullable=False)
    completed = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    @property
    def days_remaining(self) -> int:
        return (self.deadline_at - datetime.now(timezone.utc).date()).days

    @hybrid_property
    def is_urgent(self) -> bool:
        return self.days_remaining <= 3

    @is_urgent.expression
    def is_urgent(cls):
        return cls.deadline_at <= cast(func.timezone('UTC', func.now()), Date) + 3

    @hybrid_property
    def quadrant(self) -> str:
        return ('Q1' if self.is_urgent else 'Q2') if self.is_important else ('Q3' if self.is_urgent else 'Q4')

    @quadrant.expression
    def quadrant(cls):
        return case((cls.is_important & cls.is_urgent, 'Q1'), (cls.is_important, 'Q2'), (cls.is_urgent, 'Q3'), else_='Q4')

    def update_quadrant(self):
        self._quadrant = self.quadrant

    def __repr__(self) -> str:
        return f"<Task(id={self.id}, title='{self.title}', quadrant='{self.quadrant}')>"

    def to_dict(self) -> dict:
        fields = ('id', 'title', 'description', 'is_important', 'is_urgent', 'quadrant',
                  'completed', 'created_at', 'completed_at', 'deadline_at', 'days_remaining')
        return {field: getattr(self, field) for field in fields}
