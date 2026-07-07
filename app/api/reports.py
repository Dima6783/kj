from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
import io

from app.db import get_db
from app.models.user import User
from app.models.academic import Enrollment, Course, ClassGroup
from app.models.grading import Grade
from app.core.deps import role_required
from app.services.grading import weighted_average, compute_status
from app.services.export import build_report_pdf, build_report_excel
from app import i18n

router = APIRouter(prefix="/api/reports", tags=["reports"])


async def _build_course_rows(db: AsyncSession, student_id: int) -> tuple[list[dict], str]:
    enrollments = (
        await db.execute(select(Enrollment).where(Enrollment.student_id == student_id))
    ).scalars().all()

    rows = []
    class_name = "-"
    for enr in enrollments:
        course = (
            await db.execute(select(Course).where(Course.id == enr.course_id))
        ).scalar_one_or_none()
        if not course:
            continue
        if course.class_group_id:
            group = (
                await db.execute(
                    select(ClassGroup).where(ClassGroup.id == course.class_group_id)
                )
            ).scalar_one_or_none()
            if group:
                class_name = group.name

        grades = (
            await db.execute(select(Grade).where(Grade.enrollment_id == enr.id))
        ).scalars().all()
        avg = weighted_average(grades)
        rows.append({"course": course.name, "average": avg, "status": compute_status(avg)})

    return rows, class_name


@router.get("/student/{student_id}/pdf")
async def student_report_pdf(
    student_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(role_required("admin", "teacher", "student")),
):
    student = (
        await db.execute(select(User).where(User.id == student_id))
    ).scalar_one_or_none()
    if not student:
        raise HTTPException(404, i18n.t("error.student_not_found", user.preferred_lang))

    rows, class_name = await _build_course_rows(db, student_id)
    pdf_bytes = build_report_pdf(
        student.full_name, class_name, rows, lang=user.preferred_lang
    )
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=report_{student_id}.pdf"},
    )


@router.get("/student/{student_id}/excel")
async def student_report_excel(
    student_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(role_required("admin", "teacher", "student")),
):
    student = (
        await db.execute(select(User).where(User.id == student_id))
    ).scalar_one_or_none()
    if not student:
        raise HTTPException(404, i18n.t("error.student_not_found", user.preferred_lang))

    rows, class_name = await _build_course_rows(db, student_id)
    xlsx_bytes = build_report_excel(
        student.full_name, class_name, rows, lang=user.preferred_lang
    )
    return StreamingResponse(
        io.BytesIO(xlsx_bytes),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=report_{student_id}.xlsx"},
    )
