"""Data models. Pydantic rejects any category or priority outside these lists."""
from enum import Enum

from pydantic import BaseModel, Field


class Category(str, Enum):
    ELECTRICAL = "Electrical"
    MECHANICAL = "Mechanical"
    SENSOR = "Sensor"
    UNKNOWN = "Unknown"


class Priority(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class Classification(BaseModel):
    """What the classifier (LLM or rules) must produce."""
    category: Category
    priority: Priority
    reason: str = Field(min_length=1)


class ComplaintResult(Classification):
    complaint: str = Field(min_length=1)
    classified_by: str  # "llm" or "rules"
