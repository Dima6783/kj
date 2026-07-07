import io
from datetime import datetime, timezone

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment

from app import i18n


def build_report_pdf(
    student_name: str,
    class_name: str,
    course_rows: list[dict],  # [{"course": str, "average": float, "status": str}]
    lang: str = "tr",
) -> bytes:
    t = lambda key: i18n.t(key, lang)
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    width, height = A4

    y = height - 25 * mm
    c.setFont("Helvetica-Bold", 16)
    c.drawString(20 * mm, y, t("report.title"))
    y -= 12 * mm

    c.setFont("Helvetica", 11)
    c.drawString(20 * mm, y, f"{t('report.student_name')}: {student_name}")
    y -= 7 * mm
    c.drawString(20 * mm, y, f"{t('report.class')}: {class_name}")
    y -= 7 * mm
    c.drawString(
        20 * mm,
        y,
        f"{t('report.generated_on')}: {datetime.now(timezone.utc).strftime('%Y-%m-%d')}",
    )
    y -= 12 * mm

    c.setFont("Helvetica-Bold", 11)
    c.drawString(20 * mm, y, t("report.course"))
    c.drawString(110 * mm, y, t("report.average"))
    c.drawString(150 * mm, y, t("report.status"))
    y -= 6 * mm
    c.line(20 * mm, y, 190 * mm, y)
    y -= 6 * mm

    c.setFont("Helvetica", 10)
    for row in course_rows:
        status_label = t("grade.pass") if row["status"] == "pass" else t("grade.fail")
        c.drawString(20 * mm, y, str(row["course"]))
        c.drawString(110 * mm, y, str(row["average"]))
        c.drawString(150 * mm, y, status_label)
        y -= 7 * mm
        if y < 25 * mm:
            c.showPage()
            y = height - 25 * mm

    y -= 10 * mm
    c.setFont("Helvetica-Oblique", 8)
    c.drawString(20 * mm, y, t("report.footer"))

    c.save()
    buf.seek(0)
    return buf.read()


def build_report_excel(
    student_name: str,
    class_name: str,
    course_rows: list[dict],
    lang: str = "tr",
) -> bytes:
    t = lambda key: i18n.t(key, lang)
    wb = Workbook()
    ws = wb.active
    ws.title = t("report.title")[:31]

    bold = Font(bold=True)
    ws["A1"] = t("report.title")
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = f"{t('report.student_name')}: {student_name}"
    ws["A3"] = f"{t('report.class')}: {class_name}"
    ws["A4"] = f"{t('report.generated_on')}: {datetime.now(timezone.utc).strftime('%Y-%m-%d')}"

    header_row = 6
    ws.cell(row=header_row, column=1, value=t("report.course")).font = bold
    ws.cell(row=header_row, column=2, value=t("report.average")).font = bold
    ws.cell(row=header_row, column=3, value=t("report.status")).font = bold

    for i, row in enumerate(course_rows, start=header_row + 1):
        status_label = t("grade.pass") if row["status"] == "pass" else t("grade.fail")
        ws.cell(row=i, column=1, value=row["course"])
        ws.cell(row=i, column=2, value=row["average"])
        ws.cell(row=i, column=3, value=status_label)

    for col, width in zip("ABC", (35, 15, 15)):
        ws.column_dimensions[col].width = width
    ws["A1"].alignment = Alignment(horizontal="left")

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf.read()
