from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.models.user import User
from app.core.deps import role_required
from app.services.scheduling import suggest_schedule

router = APIRouter(prefix="/api/scheduling", tags=["scheduling"])


class CourseLoad(BaseModel):
    course_id: int
    teacher_id: int
    hours_per_week: int


class ScheduleRequest(BaseModel):
    courses: list[CourseLoad]


@router.post("/suggest")
async def suggest(
    data: ScheduleRequest,
    _admin: User = Depends(role_required("admin")),
):
    return suggest_schedule([c.model_dump() for c in data.courses])
