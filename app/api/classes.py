from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.models.user import User
from app.models.academic import ClassGroup, Course, Enrollment
from app.schemas.schemas import (
    ClassGroupCreate, ClassGroupOut, CourseCreate, CourseOut,
    EnrollmentCreate, EnrollmentOut,
)
from app.core.deps import role_required
from app import i18n

router = APIRouter(prefix="/api", tags=["classes"])


@router.post("/classes", response_model=ClassGroupOut, status_code=201)
async def create_class(
    data: ClassGroupCreate,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(role_required("admin")),
):
    group = ClassGroup(**data.model_dump())
    db.add(group)
    await db.commit()
    await db.refresh(group)
    return group


@router.get("/classes", response_model=list[ClassGroupOut])
async def list_classes(
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(role_required("admin", "teacher")),
):
    result = await db.execute(select(ClassGroup))
    return result.scalars().all()


@router.post("/courses", response_model=CourseOut, status_code=201)
async def create_course(
    data: CourseCreate,
    db: AsyncSession = Depends(get_db),
    _admin: User = Depends(role_required("admin")),
):
    course = Course(**data.model_dump())
    db.add(course)
    await db.commit()
    await db.refresh(course)
    return course


@router.get("/courses", response_model=list[CourseOut])
async def list_courses(
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(role_required("admin", "teacher", "student")),
):
    result = await db.execute(select(Course))
    return result.scalars().all()


@router.post("/enrollments", response_model=EnrollmentOut, status_code=201)
async def enroll_student(
    data: EnrollmentCreate,
    db: AsyncSession = Depends(get_db),
    admin: User = Depends(role_required("admin")),
):
    course = await db.execute(select(Course).where(Course.id == data.course_id))
    if not course.scalar_one_or_none():
        raise HTTPException(404, i18n.t("error.course_not_found", admin.preferred_lang))

    enrollment = Enrollment(**data.model_dump())
    db.add(enrollment)
    await db.commit()
    await db.refresh(enrollment)
    return enrollment


@router.get("/enrollments", response_model=list[EnrollmentOut])
async def list_enrollments(
    student_id: int | None = None,
    course_id: int | None = None,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(role_required("admin", "teacher")),
):
    stmt = select(Enrollment)
    if student_id:
        stmt = stmt.where(Enrollment.student_id == student_id)
    if course_id:
        stmt = stmt.where(Enrollment.course_id == course_id)
    result = await db.execute(stmt)
    return result.scalars().all()
