from dataclasses import dataclass
from typing import Optional

@dataclass
class Course:
    course_name: str
    id: Optional[int] = None
    credits: int = 0
    lecturer: Optional[str] = None

@dataclass
class Slot:
    id: str
    day_of_week: int
    start_time: str
    end_time: str
    course_id: str

@dataclass
class Schedule:
    id: str
    year: int
    term: str
    slots: list[Slot]

