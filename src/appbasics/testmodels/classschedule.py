from dataclasses import dataclass, field
from typing import Optional

@dataclass
class Course:
    id: int
    course_name: str
    credits: int = 0
    lecturer: Optional[str] = None

@dataclass
class Slot:
    id: int
    day_of_week: int
    start_time: str
    end_time: str
    course_id: id

@dataclass
class Schedule:
    id: int
    year: int
    term: str
    slots: list[Slot] = field(default_factory=list)

