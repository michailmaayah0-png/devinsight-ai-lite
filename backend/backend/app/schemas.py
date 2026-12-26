from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

IssueStatus = Literal["Open", "Triaged", "In Progress", "Resolved", "Closed", "Rejected", "Duplicate"]
IssuePriority = Literal["Low", "Medium", "High", "Critical"]


class UserCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    email: str = Field(..., min_length=5, max_length=255)
    role: str = Field(default="reporter", max_length=40)
    is_active: bool = True


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: str
    role: str
    is_active: bool


class CategoryCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)


class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str


class IssueCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    description: Optional[str] = None
    priority: IssuePriority = "Medium"
    reporter_id: int = Field(..., gt=0)
    assignee_id: Optional[int] = Field(default=None, gt=0)
    category_id: Optional[int] = Field(default=None, gt=0)


class IssueUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=200)
    description: Optional[str] = None
    status: Optional[IssueStatus] = None
    priority: Optional[IssuePriority] = None
    assignee_id: Optional[int] = Field(default=None, gt=0)
    category_id: Optional[int] = Field(default=None, gt=0)
    resolution_note: Optional[str] = Field(default=None, max_length=1000)


class IssueOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: Optional[str]
    status: str
    priority: str
    reporter_id: int
    assignee_id: Optional[int]
    category_id: Optional[int]
    created_at: datetime
    updated_at: datetime
