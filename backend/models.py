from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)

    examination_slots = db.relationship("ExaminationSlot",backref="examiner")
    bookings = db.relationship("Booking",backref="student")


class Course(db.Model):
    __tablename__ = "courses"

    id = db.Column(db.Integer,primary_key=True)
    course_code = db.Column(db.String(30),unique=True, nullable=False)
    course_name = db.Column(db.String(100),nullable=False)
    description = db.Column(db.Text,nullable=True)
    status = db.Column(db.String(20), nullable=False)


    examinations = db.relationship("Examination", backref="course")




class Examination(db.Model):
    __tablename__ = "examinations"

    id = db.Column(db.Integer,primary_key=True)
    course_id = db.Column(db.Integer,db.ForeignKey("courses.id"),nullable=False)
    examiner_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    examination_name = db.Column(db.String(100), nullable=False)
    examination_type = db.Column(db.String(30), nullable=False)
    duration = db.Column(db.Integer,nullable=False)
    maximum_marks = db.Column(db.Integer,nullable=False)
    slot_creation_start = db.Column(db.DateTime, nullable=False)
    slot_creation_end = db.Column(db.DateTime, nullable=False)
    slot_booking_start = db.Column(db.DateTime,nullable=False)
    slot_booking_end = db.Column(db.DateTime,nullable= False)
    slot_creation_open = db.Column(db.Boolean, nullable=False, default=False)
    booking_open = db.Column(db.Boolean, nullable=False, default=False)
    results_published = db.Column(db.Boolean, nullable=False, default=False)
    status = db.Column(db.String(20),nullable=False)
    instructions = db.Column(db.Text, nullable=True)


    rubrics = db.relationship("ExaminationRubric",backref="examination")
    slots = db.relationship("ExaminationSlot",backref="examination")
    assigned_examiner = db.relationship("User", foreign_keys=[examiner_id])


    



class ExaminationRubric(db.Model):
    __tablename__ = "examination_rubrics"

    id = db.Column(db.Integer,primary_key=True)
    examination_id = db.Column(db.Integer,db.ForeignKey("examinations.id"),nullable=False)
    criterion_name = db.Column(db.String(110),nullable=False)
    max_marks = db.Column(db.Integer,nullable=False)
    weightage = db.Column(db.Float,nullable=False)
    description = db.Column(db.Text,nullable= True)

    evaluation_marks = db.relationship("EvaluationRubricMark", backref="rubric")



class ExaminationSlot(db.Model):
    __tablename__ = "examination_slots"

    id = db.Column(db.Integer,primary_key=True)
    examination_id = db.Column(db.Integer,db.ForeignKey("examinations.id"),nullable=False)
    examiner_id = db.Column(db.Integer,db.ForeignKey("users.id"),nullable=False)
    date = db.Column(db.Date,nullable=False)
    start_time = db.Column(db.Time,nullable=False)
    end_time = db.Column(db.Time,nullable = False)
    max_student_capacity = db.Column(db.Integer,nullable=False)
    available_seats = db.Column(db.Integer,nullable=False)
    status = db.Column(db.String(20),nullable=False)
    meeting_link=db.Column(db.String(300),nullable=True)

    bookings = db.relationship("Booking",backref="slot")



class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer,primary_key=True)
    student_id = db.Column(db.Integer,db.ForeignKey("users.id"),nullable=False)
    slot_id = db.Column(db.Integer,db.ForeignKey("examination_slots.id"),nullable=False)
    booking_date = db.Column(db.DateTime,nullable=False)
    status = db.Column(db.String(20),nullable=False)



class Evaluation(db.Model):
    __tablename__ = "evaluations"

    id = db.Column(db.Integer,primary_key=True)
    booking_id = db.Column(db.Integer,db.ForeignKey("bookings.id"),nullable=False)
    student_id = db.Column(db.Integer,db.ForeignKey("users.id"),nullable=False)
    examiner_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    total_marks = db.Column(db.Float,nullable=False)
    remarks = db.Column(db.Text,nullable=True)
    evaluation_date = db.Column(db.DateTime,nullable=False)
    status = db.Column(db.String(20), nullable=False)

    rubric_marks = db.relationship("EvaluationRubricMark", backref="evaluation")



class EvaluationRubricMark(db.Model):
    __tablename__ = "evaluation_rubric_marks"

    id = db.Column(db.Integer, primary_key=True)
    evaluation_id = db.Column(db.Integer, db.ForeignKey("evaluations.id"), nullable=False)
    rubric_id = db.Column(db.Integer, db.ForeignKey("examination_rubrics.id"), nullable=False)
    marks_obtained = db.Column(db.Float, nullable=False)



class ExaminerProfile(db.Model):
    __tablename__= "examiner_profiles"

    examiner_id = db.Column(db.Integer,db.ForeignKey("users.id"),primary_key=True)
    name = db.Column(db.String(100),nullable=False)
    contact_details = db.Column(db.String(200),nullable=False)
    department = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(20), nullable=False) 

    must_change_password = db.Column(db.Boolean,nullable = False,default = True)

