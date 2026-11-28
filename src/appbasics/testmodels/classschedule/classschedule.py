from dataclasses import dataclass

class Course:
    id: str
    course_name: str
    credits: int
    lecturer: str

class Slot:
    id: str
    day_of_week: int
    start_time: str
    end_time: str
    course_id: str

class Schedule:
    id: str
    year: int
    term: str
    slots: list[Slot]

