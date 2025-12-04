"""Data models for the Task Manager CLI."""

from datetime import datetime
from typing import Optional
from enum import Enum
from pydantic import BaseModel, Field, field_validator


class Priority(str, Enum):
    """Priority levels for tasks."""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class Task(BaseModel):
    """Represents a single task in the task manager.
    
    Attributes:
        id: Unique identifier for the task
        title: Task title (required)
        description: Optional detailed description
        completed: Whether the task is completed
        priority: Priority level (high, medium, low) - for P2
        tags: List of tags for categorization - for P2
        due_date: Optional due date and time - for P3
        recurrence: Recurrence pattern (daily, weekly, monthly) - for P3
        created_at: Timestamp when task was created
        updated_at: Timestamp when task was last updated
    """
    
    id: int
    title: str
    description: str = ""
    completed: bool = False
    priority: Optional[Priority] = None
    tags: list[str] = Field(default_factory=list)
    due_date: Optional[datetime] = None
    recurrence: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    
    @field_validator('tags')
    @classmethod
    def normalize_tags(cls, v: list[str]) -> list[str]:
        """Normalize tags to lowercase and remove duplicates."""
        if not v:
            return []
        # Convert to lowercase and deduplicate while preserving order
        seen = set()
        normalized = []
        for tag in v:
            tag_lower = tag.lower().strip()
            if tag_lower and tag_lower not in seen:
                seen.add(tag_lower)
                normalized.append(tag_lower)
        return normalized
    
    class Config:
        """Pydantic configuration."""
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
