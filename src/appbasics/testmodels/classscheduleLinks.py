from sqlmodel import SQLModel, Field

class ScheduleSlotLink(SQLModel, table=True):
    schedule_id: int|None = Field(default=None, primary_key=True, index=True)
    slot_id: int|None = Field(default=None, primary_key=True, index=True)

class SlotCourseLink(SQLModel, table=True):
    slot_id: int|None = Field(default=None, primary_key=True, index=True)
    course_id: int | None = Field(default=None, primary_key=True, index=True)
