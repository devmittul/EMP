from datetime import datetime, date, time
from zoneinfo import ZoneInfo
from html import escape

from sqlalchemy import func

from celery_app import celery_app
from app import app as flask_app, mail
from flask_mail import Message


from models import (
    db,
    Booking,
    ExaminationSlot,
    Examination,
    Evaluation,
    User
)


import csv
import uuid
from pathlib import Path




@celery_app.task
def send_daily_exam_reminders():

    today = datetime.now(ZoneInfo(flask_app.config["APP_TIMEZONE"])).date()

    bookings = (
        Booking.query
        .join(
            ExaminationSlot,
            Booking.slot_id == ExaminationSlot.id
        )
        .join(
            Examination,
            ExaminationSlot.examination_id == Examination.id
        )
        .filter(
            Booking.status.ilike("booked"),
            ExaminationSlot.date > today,
            ~ExaminationSlot.status.ilike("cancelled"),
            ~ExaminationSlot.status.ilike("completed"),
            ~Examination.status.ilike("completed"),
            ~Examination.status.ilike("cancelled")
        )
        .order_by(
            Booking.student_id,
            ExaminationSlot.date,
            ExaminationSlot.start_time
        )
        .all()
    )

    student_reminders = {}

    for booking in bookings:

        student = booking.student

        if student.id not in student_reminders:
            student_reminders[student.id] = {
                "student": student,
                "bookings": []
            }

        student_reminders[student.id]["bookings"].append(booking)

    sent = 0
    failed = 0
    skipped_missing_email = 0

    for reminder in student_reminders.values():

        student = reminder["student"]
        student_bookings = reminder["bookings"]

        if not student.email or not student.email.strip():

            skipped_missing_email += 1

            flask_app.logger.warning(
                "Reminder skipped: student %s has no email address",
                student.id
            )
            continue

        message_body = f"""
Hello {student.name},

This is your daily reminder about your upcoming examinations.

"""

        for index, booking in enumerate(student_bookings, start=1):

            slot = booking.slot
            examination = slot.examination

            examiner_name = (
                slot.examiner.name if slot.examiner else "Not assigned"
            )

            course_name = (
                examination.course.course_name
                if examination.course else "Not specified"
            )

            instructions = (
                examination.instructions.strip()
                if examination.instructions
                and examination.instructions.strip()
                else "No additional instructions provided."
            )

            message_body += f"""
Examination {index}
------------------------------
Examination: {examination.examination_name}
Course: {course_name}
Date: {slot.date.strftime("%d %B %Y")}
Time: {slot.start_time.strftime("%I:%M %p")} - {slot.end_time.strftime("%I:%M %p")}
Assigned Examiner: {examiner_name}
Instructions: {instructions}

"""

        message_body += """
Please make the necessary preparations and arrive on time.

Regards,
Examination Management Portal
"""

        try:

            message = Message(
                subject="Daily Reminder: Your Upcoming Examinations",
                recipients=[student.email]
            )

            message.body = message_body

            mail.send(message)

            sent += 1

        except Exception:

            failed += 1

            flask_app.logger.exception(
                "Failed to send examination reminder to student %s",
                student.id
            )

    return {
        "date": today.isoformat(),
        "students_with_upcoming_examinations": len(student_reminders),
        "emails_sent": sent,
        "emails_failed": failed,
        "students_without_email": skipped_missing_email
    }







@celery_app.task
def generate_monthly_exam_report(year=None, month=None):

    if year is None and month is None:

        current_date = datetime.now(
            ZoneInfo(flask_app.config["APP_TIMEZONE"])
        ).date()

        first_day_this_month = current_date.replace(day=1)

        if first_day_this_month.month == 1:
            year = first_day_this_month.year - 1
            month = 12
        else:
            year = first_day_this_month.year
            month = first_day_this_month.month - 1

    elif year is None or month is None:
        raise ValueError("Both year and month must be provided")

    start_date = date(year, month, 1)

    if month == 12:
        end_date = date(year + 1, 1, 1)
    else:
        end_date = date(year, month + 1, 1)

    start_datetime = datetime.combine(start_date, time.min)
    end_datetime = datetime.combine(end_date, time.min)

    examinations_conducted = (
        db.session.query(
            func.count(func.distinct(Examination.id))
        )
        .join(
            ExaminationSlot,
            ExaminationSlot.examination_id == Examination.id
        )
        .filter(
            Examination.status.ilike("completed"),
            ExaminationSlot.date >= start_date,
            ExaminationSlot.date < end_date
        )
        .scalar()
        or 0
    )

    students_evaluated = (
        db.session.query(
            func.count(func.distinct(Evaluation.student_id))
        )
        .filter(
            Evaluation.status.ilike("completed"),
            Evaluation.evaluation_date >= start_datetime,
            Evaluation.evaluation_date < end_datetime
        )
        .scalar()
        or 0
    )

    completed_bookings = (
        db.session.query(
            func.count(func.distinct(Booking.id))
        )
        .join(
            ExaminationSlot,
            Booking.slot_id == ExaminationSlot.id
        )
        .filter(
            Booking.status.ilike("completed"),
            ExaminationSlot.date >= start_date,
            ExaminationSlot.date < end_date
        )
        .scalar()
        or 0
    )



    total_participants = (
        db.session.query(
            func.count(func.distinct(Booking.student_id))
        )
        .join(
            ExaminationSlot,
            Booking.slot_id == ExaminationSlot.id
        )
        .join(
            Examination,
            ExaminationSlot.examination_id == Examination.id
        )
        .filter(
            Booking.status.ilike("completed"),
            Examination.status.ilike("completed"),
            ExaminationSlot.date >= start_date,
            ExaminationSlot.date < end_date
        )
        .scalar()
        or 0
    )

    examiners_involved = (
        db.session.query(
            func.count(func.distinct(ExaminationSlot.examiner_id))
        )
        .join(
            Examination,
            ExaminationSlot.examination_id == Examination.id
        )
        .filter(
            Examination.status.ilike("completed"),
            ExaminationSlot.date >= start_date,
            ExaminationSlot.date < end_date
        )
        .scalar()
        or 0
    )




    pending_evaluations = (
        db.session.query(
            func.count(func.distinct(Booking.id))
        )
        .join(
            ExaminationSlot,
            Booking.slot_id == ExaminationSlot.id
        )
        .outerjoin(
            Evaluation,
            Evaluation.booking_id == Booking.id
        )
        .filter(
            ~Booking.status.ilike("cancelled"),
            ExaminationSlot.date >= start_date,
            ExaminationSlot.date < end_date,
            Evaluation.id.is_(None)
        )
        .scalar()
        or 0
    )

    most_active_examiners = (
        db.session.query(
            User.name,
            func.count(Evaluation.id).label("evaluation_count")
        )
        .join(
            Evaluation,
            Evaluation.examiner_id == User.id
        )
        .filter(
            Evaluation.status.ilike("completed"),
            Evaluation.evaluation_date >= start_datetime,
            Evaluation.evaluation_date < end_datetime,
            User.role.ilike("examiner")
        )
        .group_by(User.id, User.name)
        .order_by(
            func.count(Evaluation.id).desc(),
            User.name.asc()
        )
        .limit(5)
        .all()
    )

    admin = User.query.filter_by(role="admin").first()

    if not admin or not admin.email or not admin.email.strip():

        flask_app.logger.warning(
            "Monthly examination report skipped: "
            "Admin account or Admin email not found"
        )

        return {
            "report_month": start_date.strftime("%B %Y"),
            "email_sent": False,
            "reason": "Admin account or email not found"
        }

    examiner_rows = ""

    if most_active_examiners:

        for examiner_name, evaluation_count in most_active_examiners:

            examiner_rows += f"""
                <tr>
                    <td>{escape(str(examiner_name))}</td>
                    <td>{evaluation_count}</td>
                </tr>
            """

    else:

        examiner_rows = """
            <tr>
                <td colspan="2">No completed evaluations found.</td>
            </tr>
        """

    report_month = start_date.strftime("%B %Y")

    html_report = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Monthly Examination Report</title>
    </head>

    <body style="font-family: Arial, sans-serif; color: #333;">

        <h2>Monthly Examination Report</h2>

        <p>Hello {escape(admin.name)},</p>

        <p>
            Here is the examination activity report for
            <strong>{escape(report_month)}</strong>.
        </p>

        <h3>Monthly Statistics</h3>

        <table border="1" cellpadding="10"
               cellspacing="0"
               style="border-collapse: collapse; width: 100%;">

            <tr>
                <th align="left">Metric</th>
                <th align="left">Count</th>
            </tr>

            <tr>
                <td>Examinations Conducted</td>
                <td>{examinations_conducted}</td>
            </tr>

            <tr>
                <td>Students Evaluated</td>
                <td>{students_evaluated}</td>
            </tr>

            <tr>
                <td>Completed Bookings</td>
                <td>{completed_bookings}</td>
            </tr>

                        <tr>
                <td>Total Participants</td>
                <td>{total_participants}</td>
            </tr>

            <tr>
                <td>Number of Examiners Involved</td>
                <td>{examiners_involved}</td>
            </tr>

            <tr>
                <td>Pending Evaluations</td>
                <td>{pending_evaluations}</td>
            </tr>

        </table>

        <h3>Most Active Examiners</h3>

        <table border="1" cellpadding="10"
               cellspacing="0"
               style="border-collapse: collapse; width: 100%;">

            <tr>
                <th align="left">Examiner Name</th>
                <th align="left">Completed Evaluations</th>
            </tr>

            {examiner_rows}

        </table>

        <p>
            This report was automatically generated by the
            Examination Management Portal.
        </p>

        <p>Regards,<br>Examination Management Portal</p>

    </body>
    </html>
    """

    try:

        message = Message(
            subject=f"Monthly Examination Report - {report_month}",
            recipients=[admin.email],
            html=html_report
        )

        mail.send(message)

        flask_app.logger.info(
            "Monthly examination report for %s sent successfully",
            report_month
        )

        return {
            "report_month": report_month,
            "examinations_conducted": examinations_conducted,
            "students_evaluated": students_evaluated,
            "completed_bookings": completed_bookings,

            "total_participants": total_participants,
            "examiners_involved": examiners_involved,

            "pending_evaluations": pending_evaluations,
            "most_active_examiners": [
                {
                    "name": name,
                    "completed_evaluations": count
                }
                for name, count in most_active_examiners
            ],
            "email_sent": True,
            "admin_email": admin.email
        }

    except Exception:

        flask_app.logger.exception(
            "Failed to send monthly examination report for %s",
            report_month
        )

        return {
            "report_month": report_month,
            "email_sent": False,
            "reason": "Email delivery failed",
            "total_participants": total_participants,
            "examiners_involved": examiners_involved,
        }















@celery_app.task(bind=True)
def generate_student_csv_export(self, student_id):

    try:

        student = User.query.filter_by(
            id=student_id,
            role="student"
        ).first()

        if not student:
            raise ValueError("Student account not found")

        bookings = (
            Booking.query
            .filter_by(student_id=student_id)
            .order_by(Booking.booking_date.desc())
            .all()
        )

        export_directory = Path(
            flask_app.config.get("EXPORT_DIR", "/data/exports")
        ).resolve()

        export_directory.mkdir(
            parents=True,
            exist_ok=True
        )

        # Delete export files older than 24 hours.
        expiry_time = datetime.now().timestamp() - 86400

        for old_file in export_directory.glob("*.csv"):

            try:
                if old_file.stat().st_mtime < expiry_time:
                    old_file.unlink()

            except OSError:
                flask_app.logger.warning(
                    "Could not delete old export file: %s",
                    old_file.name
                )

        filename = (
            f"student_{student_id}_{uuid.uuid4().hex}.csv"
        )

        file_path = export_directory / filename

        with open(
            file_path,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as csv_file:

            writer = csv.writer(csv_file)

            # CSV column headings.
            writer.writerow([
                "Student ID",
                "Examination Name",
                "Course",
                "Examination Date",
                "Examiner",
                "Marks Obtained",
                "Maximum Marks",
                "Booking Status",
                "Examiner Remarks"
            ])

            for booking in bookings:

                slot = booking.slot
                examination = slot.examination

                course_name = (
                    examination.course.course_name
                    if examination.course else ""
                )

                examiner_name = (
                    slot.examiner.name
                    if slot.examiner else ""
                )

                # Find the completed evaluation for this booking.
                evaluation = (
                    Evaluation.query
                    .filter_by(
                        booking_id=booking.id,
                        student_id=student_id
                    )
                    .filter(
                        Evaluation.status.ilike("completed")
                    )
                    .first()
                )

                # Show marks and remarks only after results are published.
                results_available = (
                    evaluation is not None
                    and booking.status.lower() == "completed"
                    and examination.status.lower() == "completed"
                    and examination.results_published is True
                )

                if results_available:

                    marks_obtained = evaluation.total_marks
                    maximum_marks = examination.maximum_marks
                    remarks = evaluation.remarks or ""

                else:

                    marks_obtained = ""
                    maximum_marks = ""
                    remarks = ""

                # Write exactly one row for each booking.
                writer.writerow([
                    student_id,
                    examination.examination_name,
                    course_name,
                    slot.date.isoformat(),
                    examiner_name,
                    marks_obtained,
                    maximum_marks,
                    booking.status,
                    remarks
                ])

        # Send email notification.
        notification_sent = False

        try:

            message = Message(
                subject="Your Examination History Export Is Ready",
                recipients=[student.email]
            )

            message.body = f"""
Hello {student.name},

Your examination history CSV export has been generated successfully.

You can log in to the Examination Management Portal
to download your export.

Regards,
Examination Management Portal
"""

            mail.send(message)

            notification_sent = True

        except Exception:

            flask_app.logger.exception(
                "CSV export email notification failed for student %s",
                student_id
            )

        return {
            "file_path": str(file_path),
            "row_count": len(bookings),
            "notification_sent": notification_sent
        }

    except Exception:

        flask_app.logger.exception(
            "CSV export failed for student %s",
            student_id
        )

        raise
