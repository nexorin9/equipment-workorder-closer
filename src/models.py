from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional

class WorkOrderState(str, Enum):
    CREATED = "created"
    ASSIGNED = "assigned"
    ACCEPTED = "accepted"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    EVALUATED = "evaluated"

@dataclass
class Equipment:
    id: Optional[int] = None
    name: str = ""
    dept: str = ""
    location: str = ""
    equipment_type: str = ""
    qr_code: str = ""

@dataclass
class Engineer:
    id: Optional[int] = None
    name: str = ""
    specialty: str = ""
    phone: str = ""
    available: bool = True

@dataclass
class WorkOrder:
    id: Optional[int] = None
    equipment_id: int = 0
    reporter: str = ""
    reporter_dept: str = ""
    description: str = ""
    state: WorkOrderState = WorkOrderState.CREATED
    assigned_engineer_id: Optional[int] = None
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    rating: Optional[int] = None
    comment: str = ""