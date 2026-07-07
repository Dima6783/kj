from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.models.user import User
from app.models.academic import Enrollment
from app.models.grading import Grade
from app.schemas.schemas import GradeCreate, GradeOut
from app.core.deps import role_required
from app.services.grading import weighted_average, compute_status
from app import i18n

router = APIRouter(prefix="/api/grades", tags=["grades"])


@router.post("", response_model=GradeOut, status_code=201)
async def add_grade(
    data: GradeCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(role_required("teacher", "admin")),
):
    enrollment = await db.execute(
        select(Enrollment).where(Enrollment.id == data.enrollment_id)
    )
    if not enrollment.scalar_one_or_none():
        raise HTTPException(404, i18n.t("error.not_found", user.preferred_lang))

    grade = Grade(
        enrollment_id=data.enrollment_id,
        term=data.term,
        score=data.score,
        weight=data.weight,
        entered_by=user.id,
    )
    db.add(grade)
    await db.commit()
    await db.refresh(grade)
    return grade


@router.get("/enrollment/{enrollment_id}", response_model=list[GradeOut])
async def grades_for_enrollment(
    enrollment_id: int,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(role_required("teacher", "admin", "student")),
):
    result = await db.execute(select(Grade).where(Grade.enrollment_id == enrollment_id))
    return result.scalars().all()


@router.get("/enrollment/{enrollment_id}/summary")
async def grade_summary(
    enrollment_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(role_required("teacher", "admin", "student")),
):
    result = await db.execute(select(Grade).where(Grade.enrollment_id == enrollment_id))
    grades = result.scalars().all()
    avg = weighted_average(grades)
    status = compute_status(avg)
    return {
        "enrollment_id": enrollment_id,
        "average": avg,
        "status": status,
        "status_label": i18n.t(f"grade.{status}", user.preferred_lang),
        "count": len(grades),
    }
