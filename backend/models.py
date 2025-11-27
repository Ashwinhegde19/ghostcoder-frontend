"""Pydantic models for GhostCoder API."""
from typing import List, Optional
from enum import Enum
from pydantic import BaseModel, Field, HttpUrl


class ScoreGrade(str, Enum):
    """Code health score grades."""
    A = "A"
    B = "B"
    C = "C"
    D = "D"
    F = "F"


class Bug(BaseModel):
    """Represents a detected bug or issue."""
    file: str = Field(..., description="File path where the bug was found")
    line: int = Field(..., ge=1, description="Line number")
    severity: str = Field(..., description="Bug severity: low, medium, high, critical")
    message: str = Field(..., description="Description of the issue")
    rule: Optional[str] = Field(None, description="Linting rule that triggered this")


class SummonRequest(BaseModel):
    """Request body for the /summon endpoint."""
    repo_url: HttpUrl = Field(..., description="GitHub repository URL to scan")


class DebtReport(BaseModel):
    """Technical debt report output from scan_repo task."""
    bugs: List[Bug] = Field(default_factory=list, description="List of detected bugs")
    score: ScoreGrade = Field(..., description="Overall code health score A-F")
    files_scanned: int = Field(0, ge=0, description="Number of files analyzed")
    repo_url: str = Field(..., description="Scanned repository URL")


class SummonResponse(BaseModel):
    """Response from the /summon endpoint."""
    status: str = Field(..., description="Task status: pending, running, completed, failed")
    task_id: str = Field(..., description="Unique task identifier")
    report: Optional[DebtReport] = Field(None, description="Debt report if scan completed")
