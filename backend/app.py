from flask_jwt_extended import JWTManager,create_access_token,jwt_required,get_jwt_identity,get_jwt
from config import Config
from flask import Flask , request,jsonify,send_file
from models import db, User, Course, Examination, ExaminationRubric, ExaminationSlot, Booking, Evaluation, EvaluationRubricMark, ExaminerProfile
from werkzeug.security import generate_password_hash,check_password_hash
from functools import wraps
from flask_cors import CORS
from sqlalchemy.exc import SQLAlchemyError 
from datetime import datetime,time
from sqlalchemy import func, or_
from flask_mail import Mail, Message
import secrets

from pathlib import Path

from cache import init_cache , get_cached_json, set_cached_json,delete_cached_key,delete_cached_pattern

from flask import current_app





app = Flask(__name__)
app.config.from_object(Config)

CORS(app, resources={
    r"/api/*": {
        "origins": app.config["CORS_ORIGINS"]
    }
})

init_cache(app)

mail = Mail(app)

db.init_app(app)
jwt = JWTManager(app)


def role_required(required_role):

    def decorator(function):

        @wraps(function)
        @jwt_required()



        def wrapper(*args, **kwargs):

            claims = get_jwt()
            user_role = claims.get("role")

            if user_role != required_role:
                return jsonify({"message": "You do not have permission to access this resource"}),403

            if required_role == "examiner":



                examiner_id = int(get_jwt_identity())

                profile = ExaminerProfile.query.filter_by(examiner_id=examiner_id).first()

                if not profile:
                    return jsonify({"message": "examiner account not exists"}), 403

                if (profile.status or "").strip().lower() != "active":
                    return jsonify({"message": "Examiner account is deactivated"}), 403

                if profile.must_change_password:
                    return jsonify({"message": "Please change your temporary password first"}), 403
                    



            return function(*args,**kwargs)

        return wrapper

    return decorator
                





def _ensure_storage_directories(flask_app):
    """Ensure SQLite parent directory and CSV export directory exist."""
    db_uri = flask_app.config.get("SQLALCHEMY_DATABASE_URI", "")
    if db_uri.startswith("sqlite:///") and db_uri != "sqlite:///:memory:":
        raw_db_path = db_uri[len("sqlite:///"):].split("?", 1)[0]
        if raw_db_path:
            if raw_db_path.startswith("/"):
                Path(raw_db_path).parent.mkdir(parents=True, exist_ok=True)
            else:
                Path(flask_app.instance_path).mkdir(parents=True, exist_ok=True)

    Path(flask_app.config.get("EXPORT_DIR", "/data/exports")).mkdir(
        parents=True,
        exist_ok=True,
    )


with app.app_context():
    _ensure_storage_directories(app)
    db.create_all()


    admin = User.query.filter_by(role="admin").first()

    if not admin:
        admin_email = app.config.get("ADMIN_EMAIL")
        admin_password = app.config.get("ADMIN_PASSWORD")
        admin_name = app.config.get("ADMIN_NAME", "admin")

        if admin_email and admin_password:
            admin = User(
                name=admin_name,
                email=admin_email,
                password_hash=generate_password_hash(admin_password),
                role="admin",
            )
            db.session.add(admin)
            db.session.commit()
        else:
            app.logger.warning(
                "No admin user found and ADMIN_EMAIL/ADMIN_PASSWORD are not set; "
                "skipping default admin creation."
            )









@app.route("/api/register",methods = ["POST"])
def register_student():

    data = request.get_json()

    if not data:
        return jsonify({"message": "request body must contain json data"}), 400

    name = data.get("name")
    email = data.get("email")
    password = data.get("password")

    if not email or not name or not password:
        return jsonify({"message": "all fields are required"}),400


    existing_user = User.query.filter_by(email=email).first()

    if existing_user:
        return jsonify({"message":"user already exists"}),409

    hashed_passwrd = generate_password_hash(password)


    student = User(name=name,email=email,password_hash=hashed_passwrd,role="student")


    db.session.add(student)
    db.session.commit()


    return jsonify({"message":"student registered successfully"}),201




@app.route("/api/login", methods=["POST"])
def login_student():

    data = request.get_json()

    if not data:
        return jsonify({"message":"Request body must contain JSON data"}), 400


    email = data.get("email")
    password = data.get("password")


    if not email or not password:
        return jsonify({"message":"provide email and password"}), 400


    user = User.query.filter_by(email=email).first()



    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({"message":"invalid email or password"}), 401



    must_change_password = False
    
    if user.role == "examiner":

        examiner_profile = ExaminerProfile.query.filter_by(
            examiner_id=user.id
        ).first()

        if not examiner_profile:
            return jsonify({
                "message": "Examiner profile not found"
            }), 403

        if (examiner_profile.status or "").strip().lower() != "active":
            return jsonify({
                "message": "Your examiner account is deactivated"
            }), 403
        

        must_change_password = examiner_profile.must_change_password
    

    access_token = create_access_token(identity=str(user.id),
                                       additional_claims={"role":user.role, "must_change_password": must_change_password})


    return jsonify({
        "message": "login successfull",
        "access_token":access_token,
        "user":{
            "id":user.id,
            "name":user.name,
            "email":user.email,
            "role":user.role,
            "must_change_password": must_change_password
        }
    }),200





@app.route("/api/profile", methods=["GET"])
@jwt_required()


def user_profile():

    user_id = get_jwt_identity()

    user = User.query.get(int(user_id))

    if not user:
        return jsonify({
            "message":"user not found"
        }), 404

    claims = get_jwt()


    return jsonify({
        "message":" Profile accessed successfully",
        "user":{
            "id":user.id,
            "name":user.name,
            "email": user.email,
            "role":claims["role"]


        }
    }), 200
    



@app.route("/api/admin/dashboard", methods=["GET"])
@role_required("admin")
def admin_dashboard():

    total_courses = Course.query.count()
    total_examinations = Examination.query.count()

    total_examiners = User.query.filter_by(role="examiner").count()
    total_students = User.query.filter_by(role="student").count()
    total_slots = ExaminationSlot.query.count()
    total_bookings = Booking.query.count()


    return jsonify({
        "message":"Admin Stats Fetched",
        "statistics":{"total_courses": total_courses,
        "total_examinations":total_examinations,
        "total_examiners":total_examiners,
        "total_students":total_students,
        "total_slots":total_slots,
        "total_bookings":total_bookings
        }

    }),200



@app.route("/api/admin/courses",methods=["GET"])
@role_required("admin")

def get_courses():

    courses = Course.query.all()

    course_list = []

    for course in courses:
        course_list.append({
            "id":course.id,
            "course_code":course.course_code,
            "course_name":course.course_name,
            "description": course.description,
            "status": course.status
        })

    return jsonify({
        "courses":course_list
    }),200




@app.route("/api/admin/courses",methods=["POST"])
@role_required("admin")


def create_course():


    data = request.get_json(silent=True)

    if not data:
        return jsonify({"message": "Request body is required"}),400
    

    course_code = data.get("course_code")
    course_name = data.get("course_name")
    description = data.get("description")
    status = data.get("status")


    
    if not course_code or not course_name or not status:
        return jsonify({"message": "Field is important"}),400

    existing_course = Course.query.filter_by(course_code=course_code.strip()).first()

    if existing_course:
        return jsonify({"message":"course already exists"}),409



    new_course = Course(
        course_code = course_code.strip(),
        course_name = course_name.strip(),
        description = description,
        status = status.strip()
                
    )


    try:
        db.session.add(new_course)
        db.session.commit()

    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"message": "Database error"}),500

    return jsonify({
        "message": "course created successfully",
        "course_id":new_course.id,
    }),201





@app.route("/api/admin/courses/<int:course_id>",methods=["PUT"])
@role_required("admin")

def update_course(course_id):

    course = Course.query.get(course_id)

    if not course:
        return jsonify({"message": "Course not found"}),404

    data = request.get_json(silent=True)

    if not data:
        return jsonify({"message":"request body is required"}),400

    

    course_code = data.get("course_code")
    course_name = data.get("course_name")
    status = data.get("status")
    description = data.get("description")

    

    if not course_code or not course_name or not status:
        return jsonify({"message": "All required fields are required"}),400


    
    if not course_code.strip() or not course_name.strip() or not status.strip():
        return jsonify({"message": "Fields cannot be empty"}), 400


    existing_course = Course.query.filter(Course.course_code == course_code.strip(),Course.id != course_id).first()

    if existing_course:
        return jsonify({
            "message": "Course code already exists"
        }),409


    course.course_code = course_code.strip()
    course.course_name = course_name.strip()
    course.status = status.strip()
    course.description = description.strip() if description else None




    try:
        db.session.commit()

    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({
            "message": "Database error"
        }),500

    return jsonify({
        "message": "Course updated successfully",
        "course_id": course.id
    }), 200


    


@app.route("/api/admin/courses/<int:course_id>",methods=["DELETE"])
@role_required("admin")

def delete_course(course_id):

    course = Course.query.get(course_id)

    if not course:
        return jsonify({"message":"course not found"}),404

    if course.examinations:
        return jsonify({"message":"Cannot delete course because examinations are linked to it"}), 409

    try:
        db.session.delete(course)
        db.session.commit()

    except SQLAlchemyError:
        db.session.rollback()

        return jsonify({"message":"db error"}),500


    return jsonify({
        "message": "Course deleted successfully"
    }),200











@app.route("/api/admin/examinations", methods=["GET"])
@role_required("admin")
def get_examinations():

    search = request.args.get("search", "").strip()

    cache_key = (
        f"{current_app.config['CACHE_KEY_PREFIX']}:"
        f"admin:examinations:search:{search}"
    )

    cached_data = get_cached_json(cache_key)

    if cached_data is not None:
        return jsonify(cached_data), 200

    query = Examination.query

    if search:
        conditions = [
            Examination.examination_name.ilike(f"%{search}%")
        ]

        if search.isdigit():
            conditions.append(Examination.id == int(search))

        query = query.filter(or_(*conditions))

    examinations = query.order_by(
        Examination.id.desc()
    ).all()

    examination_list = []

    for examination in examinations:
        examination_list.append({
            "id": examination.id,
            "course_id": examination.course_id,
            "examination_name": examination.examination_name,
            "examination_type": examination.examination_type,
            "duration": examination.duration,
            "maximum_marks": examination.maximum_marks,
            "slot_creation_start": examination.slot_creation_start.isoformat(),
            "slot_creation_end": examination.slot_creation_end.isoformat(),
            "slot_booking_start": examination.slot_booking_start.isoformat(),
            "slot_booking_end": examination.slot_booking_end.isoformat(),
            "status": examination.status,
            "slot_creation_open": examination.slot_creation_open,
            "booking_open": examination.booking_open,
            "results_published": examination.results_published,
            "examiner_id": examination.examiner_id,
            "examiner_name": examination.assigned_examiner.name
                if examination.assigned_examiner else None,
            "instructions": examination.instructions,
        })

    response_data = {
        "examinations": examination_list
    }

    set_cached_json(
        cache_key,
        response_data,
        current_app.config["CACHE_TTL_ADMIN_EXAMINATIONS"]
    )

    return jsonify(response_data), 200




def parse_and_validate_examination_data(data):
    """Validate and parse examination payload shared by create and update routes."""
    if not isinstance(data, dict) or not data:
        return None, (jsonify({"message": "Valid JSON request body is required"}), 400)

    required_fields = [
        "course_id",
        "examination_name",
        "examination_type",
        "duration",
        "maximum_marks",
        "slot_creation_start",
        "slot_creation_end",
        "slot_booking_start",
        "slot_booking_end",
        "examiner_id",
    ]

    for field in required_fields:
        if field not in data or data[field] is None or (
            isinstance(data[field], str) and not data[field].strip()
        ):
            return None, (jsonify({"message": f"{field} is required"}), 400)

    try:
        course_id = int(data["course_id"])
        examiner_id = int(data["examiner_id"])
        duration = int(data["duration"])
        maximum_marks = int(data["maximum_marks"])
        slot_creation_start = datetime.fromisoformat(data["slot_creation_start"])
        slot_creation_end = datetime.fromisoformat(data["slot_creation_end"])
        slot_booking_start = datetime.fromisoformat(data["slot_booking_start"])
        slot_booking_end = datetime.fromisoformat(data["slot_booking_end"])
    except (ValueError, TypeError):
        return None, (jsonify({"message": "Invalid examination data"}), 400)

    if duration <= 0 or maximum_marks <= 0:
        return None, (
            jsonify({"message": "Duration and maximum marks must be positive"}),
            400,
        )

    course = db.session.get(Course, course_id)
    if not course:
        return None, (jsonify({"message": "Course not found"}), 404)

    examiner_user = User.query.filter_by(id=examiner_id, role="examiner").first()
    profile = ExaminerProfile.query.filter_by(examiner_id=examiner_id).first()
    if not examiner_user or not profile or (profile.status or "").strip().lower() != "active":
        return None, (jsonify({"message": "Active examiner not found"}), 404)

    if slot_creation_start >= slot_creation_end:
        return None, (jsonify({"message": "Slot creation start must be before its end"}), 400)

    if slot_booking_start >= slot_booking_end:
        return None, (jsonify({"message": "Slot booking start must be before its end"}), 400)

    if slot_booking_start <= slot_creation_end:
        return None, (
            jsonify({"message": "Student booking must start after the slot creation period ends"}),
            400,
        )

    return {
        "course_id": course_id,
        "examination_name": data["examination_name"].strip(),
        "examination_type": data["examination_type"].strip(),
        "duration": duration,
        "maximum_marks": maximum_marks,
        "slot_creation_start": slot_creation_start,
        "slot_creation_end": slot_creation_end,
        "slot_booking_start": slot_booking_start,
        "slot_booking_end": slot_booking_end,
        "examiner_id": examiner_user.id,
        "instructions": data.get("instructions", "").strip()
            if isinstance(data.get("instructions", ""), str)
            else "",
    }, None


@app.route("/api/admin/examinations",methods=["POST"])
@role_required("admin")
def create_examination():
    data = request.get_json(silent=True)
    validated, error_response = parse_and_validate_examination_data(data)
    if error_response:
        return error_response

    try:
        examination = Examination(
            course_id=validated["course_id"],
            examination_name=validated["examination_name"],
            examination_type=validated["examination_type"],
            duration=validated["duration"],
            maximum_marks=validated["maximum_marks"],
            slot_creation_start=validated["slot_creation_start"],
            slot_creation_end=validated["slot_creation_end"],
            slot_booking_start=validated["slot_booking_start"],
            slot_booking_end=validated["slot_booking_end"],
            slot_creation_open=False,
            booking_open=False,
            results_published=False,
            status="Draft",
            examiner_id=validated["examiner_id"],
            instructions=validated["instructions"],
        )

        db.session.add(examination)
        db.session.commit()



        delete_cached_pattern(f"{current_app.config['CACHE_KEY_PREFIX']}:admin:examinations:*")

        delete_cached_pattern(f"{current_app.config['CACHE_KEY_PREFIX']}:student:examinations:*")




        return jsonify({
            "message": "Examination created successfully",
            "examination_id": examination.id,
            "status": examination.status
        }), 201

    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"message": "Database error occurred"}), 500


@app.route("/api/admin/examinations/<int:exam_id>", methods=["PUT"])
@role_required("admin")
def update_examination(exam_id):
    examination = db.session.get(Examination, exam_id)

    if not examination:
        return jsonify({"message": "Examination not found"}), 404

    data = request.get_json(silent=True)
    validated, error_response = parse_and_validate_examination_data(data)
    if error_response:
        return error_response

    exam_slots = ExaminationSlot.query.filter_by(examination_id=exam_id).all()
    new_slot_booking_end = validated["slot_booking_end"]

    for slot in exam_slots:
        if (slot.status or "").strip().lower() == "cancelled":
            continue
        slot_start = datetime.combine(slot.date, slot.start_time)
        if slot_start <= new_slot_booking_end:
            return jsonify({
                "message": (
                    f"Cannot update examination dates: existing slot #{slot.id} "
                    f"({slot.date.isoformat()} {slot.start_time.strftime('%H:%M')}) "
                    "must start after the student booking period ends"
                )
            }), 409

    new_examiner_id = validated["examiner_id"]
    examiner_changed = new_examiner_id != examination.examiner_id
    active_slots = []

    if examiner_changed:
        if (examination.status or "").strip().lower() == "completed":
            return jsonify({
                "message": "Cannot reassign examiner for a completed examination"
            }), 409

        active_slots = [
            slot for slot in exam_slots
            if (slot.status or "").strip().lower() not in ("completed", "cancelled")
        ]




        if active_slots:
            active_slot_ids = [slot.id for slot in active_slots]
            active_evaluation = (
                db.session.query(Evaluation.id)
                .join(Booking, Evaluation.booking_id == Booking.id)
                .filter(Booking.slot_id.in_(active_slot_ids))
                .first()
            )
            if active_evaluation:
                return jsonify({
                    "message": "Cannot reassign examiner because evaluations already exist for active slots in this examination"
                }), 409

    try:
        examination.course_id = validated["course_id"]
        examination.examination_name = validated["examination_name"]
        examination.examination_type = validated["examination_type"]
        examination.duration = validated["duration"]
        examination.maximum_marks = validated["maximum_marks"]
        examination.slot_creation_start = validated["slot_creation_start"]
        examination.slot_creation_end = validated["slot_creation_end"]
        examination.slot_booking_start = validated["slot_booking_start"]
        examination.slot_booking_end = validated["slot_booking_end"]
        examination.instructions = validated["instructions"]

        if examiner_changed:
            examination.examiner_id = new_examiner_id
            for slot in active_slots:
                slot.examiner_id = new_examiner_id

        db.session.commit()




        delete_cached_pattern(f"{current_app.config['CACHE_KEY_PREFIX']}:admin:examinations:*")

        delete_cached_pattern(f"{current_app.config['CACHE_KEY_PREFIX']}:student:examinations:*")

        delete_cached_pattern(f"{current_app.config['CACHE_KEY_PREFIX']}:student:examination-slots:exam:{exam_id}:*")










        return jsonify({
            "message": "Examination updated successfully",
            "examiner_id": examination.examiner_id,
            "synchronized_slots": len(active_slots) if examiner_changed else 0
        }), 200

    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"message": "Database error occurred"}), 500
    

@app.route("/api/admin/examinations/<int:exam_id>/slot-creation", methods=["PUT"])
@role_required("admin")
def toggle_slot_creation(exam_id):
    examination = Examination.query.get(exam_id)

    if not examination:
        return jsonify({"message": "Examination not found"}), 404

    data = request.get_json()

    if not data or not isinstance(data.get("is_open"), bool):
        return jsonify({"message": "is_open must be true or false"}), 400

    current_status = (examination.status or "").strip().lower()

    if current_status == "completed":
        return jsonify({"message": "Completed examinations cannot be modified"}), 409

    is_open = data["is_open"]

    if is_open:
        examination.slot_creation_open = True
        if not examination.booking_open:
            examination.status = "Slot Creation"
    else:
        examination.slot_creation_open = False

    try:
        db.session.commit()




        delete_cached_pattern(f"{current_app.config['CACHE_KEY_PREFIX']}:admin:examinations:*")

        delete_cached_pattern(f"{current_app.config['CACHE_KEY_PREFIX']}:student:examinations:*")







    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"message": "Database error occurred"}), 500

    return jsonify({
        "message": "Examiner slot creation updated successfully",
        "slot_creation_open": examination.slot_creation_open,
        "status": examination.status
    }), 200




@app.route("/api/admin/examinations/<int:exam_id>/booking", methods=["PUT"])
@role_required("admin")
def toggle_booking(exam_id):
    examination = Examination.query.get(exam_id)

    if not examination:
        return jsonify({"message": "Examination not found"}), 404

    data = request.get_json()

    if not data or not isinstance(data.get("is_open"), bool):
        return jsonify({"message": "is_open must be true or false"}), 400

    current_status = (examination.status or "").strip().lower()

    if current_status == "completed":
        return jsonify({"message": "Completed examinations cannot be modified"}), 409

    is_open = data["is_open"]

    if is_open:
        examination.booking_open = True
        examination.status = "Booking Open"
    else:
        was_booking_open = examination.booking_open
        examination.booking_open = False

        if current_status in ["booking open", "closed"] or (
            current_status == "scheduled" and was_booking_open
        ):
            examination.status = "Closed"

    try:
        db.session.commit()



        delete_cached_pattern(f"{current_app.config['CACHE_KEY_PREFIX']}:admin:examinations:*")
        delete_cached_pattern(f"{current_app.config['CACHE_KEY_PREFIX']}:student:examinations:*")




    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"message": "Database error occurred"}), 500

    return jsonify({
        "message": "Student booking updated successfully",
        "booking_open": examination.booking_open,
        "status": examination.status
    }), 200


@app.route("/api/admin/examinations/<int:exam_id>/publish-results", methods=["PUT"])
@role_required("admin")
def publish_examination_results(exam_id):
    examination = Examination.query.get(exam_id)

    if not examination:
        return jsonify({"message": "Examination not found"}), 404

    if (examination.status or "").strip().lower() != "completed":
        return jsonify({
            "message": "Only completed examinations can have results published"
        }), 409

    if examination.results_published:
        return jsonify({
            "message": "Results are already published"
        }), 409

    examination.results_published = True

    try:
        db.session.commit()





        delete_cached_pattern(f"{current_app.config['CACHE_KEY_PREFIX']}:admin:examinations:*")








    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"message": "Database error occurred"}), 500

    return jsonify({
        "message": "Examination results published successfully",
        "examination_id": examination.id,
        "results_published": examination.results_published
    }), 200






@app.route("/api/admin/examinations/<int:exam_id>", methods=["DELETE"])
@role_required("admin")

def delete_examination(exam_id):
    examination = Examination.query.get(exam_id)

    if not examination:
        return jsonify({
            "message": "Examination not found"
        }), 404

    if examination.rubrics or examination.slots:
        return jsonify({
            "message": "Cannot delete examination because rubrics or slots are associated with it"
        }), 409



    try:
        db.session.delete(examination)
        db.session.commit()




        delete_cached_pattern(f"{current_app.config['CACHE_KEY_PREFIX']}:admin:examinations:*")

        delete_cached_pattern(f"{current_app.config['CACHE_KEY_PREFIX']}:student:examinations:*")







        return jsonify({
            "message": "Examination deleted successfully"

        }), 200

    

    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({
            "message": "Database error occurred"
        }), 500








@app.route("/api/admin/rubrics", methods=["GET"])
@role_required("admin")
def get_rubrics():

    cache_key = (
        f"{current_app.config['CACHE_KEY_PREFIX']}:"
        f"admin:rubrics:all"
    )

    cached_data = get_cached_json(cache_key)

    if cached_data is not None:
        return jsonify(cached_data), 200

    rubrics = ExaminationRubric.query.all()

    rubrics_list = []

    for rubric in rubrics:
        rubrics_list.append({
            "id": rubric.id,
            "examination_id": rubric.examination_id,
            "examination_name": rubric.examination.examination_name,
            "criterion_name": rubric.criterion_name,
            "max_marks": rubric.max_marks,
            "weightage": rubric.weightage,
            "description": rubric.description
        })

    response_data = {
        "rubrics": rubrics_list
    }

    set_cached_json(
        cache_key,
        response_data,
        current_app.config["CACHE_TTL_ADMIN_RUBRICS"]
    )

    return jsonify(response_data), 200









@app.route("/api/admin/rubrics", methods=["POST"])
@role_required("admin")

def create_rubrics():
    data = request.get_json()

    if not data:
        return jsonify({
            "message": "request body is required",

        }),400


    required_fields = [
        "examination_id",
        "criterion_name",
        "max_marks",
        "weightage"

    ]

    for field in required_fields:
        if field not in data or data[field] is None or (isinstance(data[field],str) and not data[field].strip()):
            return jsonify({
                "message": f"{field} is required"
            }),400



    try:
        examination_id = int(data["examination_id"])
        max_marks = int(data["max_marks"])
        weightage = float(data["weightage"])


        if examination_id <= 0 or max_marks <=0 or weightage <=0:

            return jsonify({
                "message": "Examination ID, maximum marks and weightage must be positive"
            }), 400




        examination = Examination.query.get(examination_id)

        if not examination:
            return jsonify({
                "message": "Examination not found"

            }),404


        rubric = ExaminationRubric(
            examination_id = examination_id,
            criterion_name = data["criterion_name"].strip(),
            max_marks = max_marks,
            weightage = weightage,
            description = data.get("description").strip() if data.get("description") else None
        
        )

        db.session.add(rubric)
        db.session.commit()


        delete_cached_key(f"{current_app.config['CACHE_KEY_PREFIX']}:admin:rubrics:all")



        return jsonify({
            "message": "Ruric created successfully",
            "rubric_id": rubric.id
        }),201


    except(TypeError,ValueError):
        return jsonify({
            "message": "Invalid rubric data"
        }),400

    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({
            "message": "Database error occurred"
        }), 500

    


@app.route("/api/admin/rubrics/<int:rubric_id>", methods=["PUT"])
@role_required("admin")
def update_rubric(rubric_id):

    rubric = ExaminationRubric.query.get(rubric_id)

    if not rubric:
        return jsonify({
            "message": "Rubric not found"
        }), 404

    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "message": "Request body is required"
        }), 400

    required_fields = [
        "examination_id",
        "criterion_name",
        "max_marks",
        "weightage"
    ]

    for field in required_fields:
        if field not in data or data[field] is None or (
            isinstance(data[field], str) and not data[field].strip()
        ):
            return jsonify({
                "message": f"{field} is required"
            }), 400

    try:
        
        examination_id = int(data["examination_id"])
        max_marks = int(data["max_marks"])
        weightage = float(data["weightage"])

        if examination_id <= 0 or max_marks <= 0 or weightage <= 0:
            return jsonify({
                "message": "Examination ID, maximum marks and weightage must be positive"
            }), 400

        examination = Examination.query.get(examination_id)

        if not examination:
            return jsonify({
                "message": "Examination not found"
            }), 404

        rubric.examination_id = examination_id
        rubric.criterion_name = data["criterion_name"].strip()
        rubric.max_marks = max_marks
        rubric.weightage = weightage
        rubric.description = data.get("description").strip() if data.get("description") else None



        db.session.commit()

        delete_cached_key(f"{current_app.config['CACHE_KEY_PREFIX']}:admin:rubrics:all")






        return jsonify({
            "message": "Rubric updated successfully",
            "rubric_id": rubric.id
        }), 200

    except (ValueError, TypeError):
        return jsonify({
            "message": "Invalid rubric data"
        }), 400

    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({
            "message": "Database error occurred"
        }), 500





@app.route("/api/admin/rubrics/<int:rubric_id>", methods = ["DELETE"])

@role_required("admin")
def delete_rubric(rubric_id):

    rubric = ExaminationRubric.query.get(rubric_id)

    if not rubric:
        return jsonify({
            "message": "rubrics not exists"
        }),404

    try:
        db.session.delete(rubric)

        db.session.commit()


        delete_cached_key(f"{current_app.config['CACHE_KEY_PREFIX']}:admin:rubrics:all")


        return jsonify({
            "message":"Rubric deleted successfully"
        }),200

    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({
            "message": "Database error occurred"
        }),500







@app.route("/api/admin/examiners", methods=["GET"])
@role_required("admin")
def get_examiners():

    search = request.args.get("search", "").strip()

    query = db.session.query(User, ExaminerProfile).join(
        ExaminerProfile,
        ExaminerProfile.examiner_id == User.id
    ).filter(User.role == "examiner")

    if search:
        conditions = [
            User.name.ilike(f"%{search}%")
        ]

        if search.isdigit():
            conditions.append(User.id == int(search))

        query = query.filter(or_(*conditions))

    examiners = query.order_by(User.id.desc()).all()

    examiner_list = []

    for user, profile in examiners:
        examiner_list.append({
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "contact_details": profile.contact_details,
            "department": profile.department,
            "status": profile.status
        })

    return jsonify({"examiners": examiner_list}), 200





@app.route("/api/admin/examiners", methods=["POST"])
@role_required("admin")
def create_examiner():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "message": "Request body is required"
        }), 400

    required_fields = [
        "name",
        "email",
        "contact_details",
        "department"
    ]

    for field in required_fields:

        if field not in data or data[field] is None or (
            isinstance(data[field], str) and not data[field].strip()
        ):
            return jsonify({
                "message": f"{field} is required"
            }), 400

    name = data["name"].strip()
    email = data["email"].strip().lower()
    contact_details = data["contact_details"].strip()
    department = data["department"].strip()

    existing_user = User.query.filter_by(email=email).first()

    if existing_user:
        return jsonify({
            "message": "Email already exists"
        }), 409

    temporary_password = secrets.token_urlsafe(12)

    examiner_user = User(
        name=name,
        email=email,
        password_hash=generate_password_hash(temporary_password),
        role="examiner"
    )

    try:

        db.session.add(examiner_user)

        db.session.flush()

        examiner_profile = ExaminerProfile(
            examiner_id=examiner_user.id,
            name=name,
            contact_details=contact_details,
            department=department,
            status="active",
            must_change_password=True
        )

        db.session.add(examiner_profile)

        db.session.commit()

    except SQLAlchemyError:

        db.session.rollback()

        return jsonify({
            "message": "Database error while creating examiner"
        }), 500

    try:

        send_examiner_credentials(
            examiner_user.name,
            examiner_user.email,
            temporary_password
        )

    except Exception:

        try:

            db.session.delete(examiner_profile)
            db.session.delete(examiner_user)

            db.session.commit()

        except SQLAlchemyError:

            db.session.rollback()

            return jsonify({
                "message": "Email failed and account cleanup failed. Contact admin."
            }), 500

        return jsonify({
            "message": "Email delivery failed. Examiner account was not created."
        }), 502

    return jsonify({
        "message": "Examiner account created and credentials emailed successfully.",
        "examiner_id": examiner_user.id,
        "status": examiner_profile.status
    }), 201





def update_examiner_status(examiner_id, expected_status, target_status, invalid_message, success_message):
    """Transition an examiner's profile status from expected_status to target_status."""
    examiner = User.query.filter_by(id=examiner_id, role="examiner").first()
    if not examiner:
        return jsonify({"message": "Examiner not found"}), 404

    profile = ExaminerProfile.query.filter_by(examiner_id=examiner_id).first()
    if not profile:
        return jsonify({"message": "Examiner profile not found"}), 404

    if (profile.status or "").strip().lower() != expected_status:
        return jsonify({"message": invalid_message}), 409

    profile.status = target_status

    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"message": "Database error occurred"}), 500

    return jsonify({
        "message": success_message,
        "status": profile.status
    }), 200


@app.route("/api/admin/examiners/<int:examiner_id>/activate", methods=["PUT"])
@role_required("admin")
def activate_examiner(examiner_id):
    return update_examiner_status(
        examiner_id=examiner_id,
        expected_status="deactivated",
        target_status="active",
        invalid_message="Only deactivated examiners can be activated",
        success_message="Examiner activated successfully",
    )


@app.route("/api/admin/examiners/<int:examiner_id>/deactivate", methods=["PUT"])
@role_required("admin")
def deactivate_examiner(examiner_id):
    return update_examiner_status(
        examiner_id=examiner_id,
        expected_status="active",
        target_status="deactivated",
        invalid_message="Only active examiners can be deactivated",
        success_message="Examiner deactivated successfully",
    )










@app.route("/api/admin/registered-students", methods=["GET"])
@role_required("admin")
def get_registered_students():

    exam_id = request.args.get("exam_id")
    search = request.args.get("search", "").strip()

    try:
        exam_id = int(exam_id) if exam_id else None

        if exam_id is not None and exam_id <= 0:
            return jsonify({
                "message": "Examination ID must be positive"
            }), 400

        query = User.query.filter_by(role="student")

        if search:
            if search.isdigit():
                query = query.filter(User.id == int(search))
            else:
                query = query.filter(
                    User.name.ilike(f"%{search}%")
                )

        students = query.order_by(User.id.desc()).all()

        registered_students = []

        for student in students:

            bookings = Booking.query.filter_by(
                student_id=student.id
            ).all()

            student_bookings = []

            for booking in bookings:

                slot = booking.slot
                examination = slot.examination

                if exam_id is not None and examination.id != exam_id:
                    continue

                student_bookings.append({
                    "exam_id": examination.id,
                    "examination_name": examination.examination_name,
                    "slot_booking_date": slot.date.isoformat(),
                    "slot_start_time": slot.start_time.isoformat(),
                    "slot_end_time": slot.end_time.isoformat(),
                    "booking_date": booking.booking_date.isoformat(),
                    "status": booking.status
                })

            if exam_id is not None and not student_bookings:
                continue

            registered_students.append({
                "student_id": student.id,
                "student_name": student.name,
                "email": student.email,
                "bookings": student_bookings
            })

        return jsonify({
            "registered_students": registered_students
        }), 200

    except (ValueError, TypeError):
        return jsonify({
            "message": "Examination ID must be a valid integer"
        }), 400

    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({
            "message": "Database error occurred"
        }), 500






@app.route("/api/admin/bookings", methods=["GET"])
@role_required("admin")
def get_admin_bookings():

    search = request.args.get("search", "").strip()

    try:
        query = db.session.query(
            Booking, User, ExaminationSlot, Examination
        ).join(
            User, Booking.student_id == User.id
        ).join(
            ExaminationSlot, Booking.slot_id == ExaminationSlot.id
        ).join(
            Examination, ExaminationSlot.examination_id == Examination.id
        ).filter(
            User.role == "student"
        )

        if search:
            conditions = [
                User.name.ilike(f"%{search}%")
            ]

            if search.isdigit():
                search_id = int(search)

                conditions.extend([
                    Booking.id == search_id,
                    User.id == search_id
                ])

            query = query.filter(or_(*conditions))

        records = query.order_by(Booking.id.desc()).all()

        bookings = []

        for booking, student, slot, examination in records:

            bookings.append({
                "booking_id": booking.id,
                "student_id": student.id,
                "student_name": student.name,
                "examination_id": examination.id,
                "examination_name": examination.examination_name,
                "course_id": examination.course_id,
                "slot_id": slot.id,
                "slot_date": slot.date.isoformat(),
                "start_time": slot.start_time.isoformat(),
                "end_time": slot.end_time.isoformat(),
                "booking_date": booking.booking_date.isoformat(),
                "status": booking.status
            })

        return jsonify({
            "bookings": bookings
        }), 200

    except SQLAlchemyError:
        db.session.rollback()

        return jsonify({
            "message": "Database error occurred"
        }), 500






def validate_examination_booking_eligibility(examination, current_time=None):
    """Verify examination booking_open flag, booking period window, and status allow booking."""
    if current_time is None:
        current_time = datetime.now()

    if not examination.booking_open:
        return jsonify({
            "message": "Student booking is currently closed"
        }), 403

    if not (
        examination.slot_booking_start
        <= current_time
        <= examination.slot_booking_end
    ):
        return jsonify({
            "message": "Booking period is not active"
        }), 403

    if (examination.status or "").strip().lower() not in ["booking open", "scheduled"]:
        return jsonify({
            "message": "This examination is not open for booking"
        }), 409

    return None






@app.route("/api/admin/bookings/<int:booking_id>/reschedule",
           methods=["PUT"])
@role_required("admin")
def reschedule_booking(booking_id):

    data = request.get_json(silent=True)

    if not data or not data.get("new_slot_id"):
        return jsonify({"message": "New slot ID is required"}), 400

    try:
        new_slot_id = int(data["new_slot_id"])
    except (ValueError, TypeError):
        return jsonify({"message": "Invalid slot ID"}), 400

    booking = db.session.get(Booking, booking_id)

    if not booking:
        return jsonify({"message": "Booking not found"}), 404

    if (booking.status or "").strip().lower() in ["cancelled", "completed"]:
        return jsonify({
            "message": "Cancelled or completed bookings cannot be rescheduled"
        }), 409

    existing_evaluation = Evaluation.query.filter_by(booking_id=booking.id).first()

    if existing_evaluation:
        return jsonify({
            "message": "Evaluated bookings cannot be rescheduled"
        }), 409

    old_slot = db.session.get(ExaminationSlot, booking.slot_id)
    new_slot = db.session.get(ExaminationSlot, new_slot_id)

    if not old_slot or not new_slot:
        return jsonify({"message": "Slot not found"}), 404

    if (old_slot.status or "").strip().lower() == "completed":
        return jsonify({
            "message": "Bookings in completed slots cannot be rescheduled"
        }), 409

    old_examination = old_slot.examination
    new_examination = new_slot.examination

    if not old_examination or not new_examination:
        return jsonify({"message": "Examination not found"}), 404

    if (old_examination.status or "").strip().lower() == "completed":
        return jsonify({
            "message": "Bookings for completed examinations cannot be rescheduled"
        }), 409

    if old_slot.id == new_slot.id:
        return jsonify({"message": "Booking already belongs to this slot"}), 400

    if old_slot.examination_id != new_slot.examination_id:
        return jsonify({
            "message": "Cannot move booking to a different examination"
        }), 400

    if (new_slot.status or "").strip().lower() != "available":
        return jsonify({"message": "New slot is not available"}), 409

    if new_slot.available_seats <= 0:
        return jsonify({"message": "New slot has no available seats"}), 409

    current_time = datetime.now()
    eligibility_error = validate_examination_booking_eligibility(
        new_examination, current_time
    )
    if eligibility_error:
        return eligibility_error

    new_slot_start = datetime.combine(new_slot.date, new_slot.start_time)
    if new_slot_start <= current_time:
        return jsonify({
            "message": "Cannot reschedule booking to a past or already started slot"
        }), 400

    if new_slot_start <= new_examination.slot_booking_end:
        return jsonify({
            "message": "New slot must be scheduled after the booking period ends"
        }), 400


    duplicate = Booking.query.join(
        ExaminationSlot,
        Booking.slot_id == ExaminationSlot.id
    ).filter(
        Booking.student_id == booking.student_id,
        ExaminationSlot.examination_id == new_slot.examination_id,
        Booking.id != booking.id,
        ~Booking.status.ilike("cancelled")
    ).first()

    if duplicate:
        return jsonify({
            "message": "Student already has another booking for this examination"
        }), 409


    try:

        old_slot.available_seats = min(
            old_slot.available_seats + 1,
            old_slot.max_student_capacity
        )


        if old_slot.available_seats > 0 and old_slot.status.lower() == "full":
            old_slot.status = "Available"


        new_slot.available_seats -= 1

        if new_slot.available_seats == 0:
            new_slot.status = "Full"

        elif new_slot.status.lower() == "full":
            new_slot.status = "Available"

        booking.slot_id = new_slot.id

        db.session.commit()

        delete_cached_pattern(
            f"{current_app.config['CACHE_KEY_PREFIX']}:student:examination-slots:exam:{old_examination.id}:*"
        )
        delete_cached_pattern(
            f"{current_app.config['CACHE_KEY_PREFIX']}:student:examination-slots:exam:{new_examination.id}:*"
        )

        return jsonify({
            "message": "Booking rescheduled successfully"
        }), 200

    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"message": "Database error"}), 500














@app.route("/api/admin/history", methods=["GET"])
@role_required("admin")
def get_admin_history():

    try:
        bookings = Booking.query.join(
            User, Booking.student_id == User.id
        ).join(
            ExaminationSlot, Booking.slot_id == ExaminationSlot.id
        ).join(
            Examination, ExaminationSlot.examination_id == Examination.id
        ).order_by(
            Booking.booking_date.desc()
        ).all()

        booking_history = []

        for booking in bookings:

            slot = booking.slot
            examination = slot.examination
            evaluation = Evaluation.query.filter_by(
                booking_id=booking.id
            ).first()
            evaluator = (
                db.session.get(User, evaluation.examiner_id)
                if evaluation else None
            )

            booking_history.append({
                "booking_id": booking.id,
                "student_id": booking.student_id,
                "student_name": booking.student.name,
                "examination_id": examination.id,
                "examination_name": examination.examination_name,
                "course_name": examination.course.course_name if examination.course else None,
                "slot_id": slot.id,
                "examiner_name": slot.examiner.name if slot.examiner else None,
                "date": slot.date.isoformat(),
                "start_time": slot.start_time.isoformat(),
                "end_time": slot.end_time.isoformat(),
                "booking_date": booking.booking_date.isoformat(),
                "booking_status": booking.status,
                "evaluation_status": evaluation.status if evaluation else "Pending",
                "total_marks": evaluation.total_marks if evaluation else None,
                "evaluated_by": evaluator.name if evaluator else None
            })

        examinations = Examination.query.order_by(
            Examination.id.desc()
        ).all()

        examination_history = []

        for examination in examinations:
            examination_history.append({
                "id": examination.id,
                "name": examination.examination_name,
                "type": examination.examination_type,
                "status": examination.status,
                "course_name": examination.course.course_name
            })

        return jsonify({
            "bookings": booking_history,
            "examinations": examination_history
        }), 200

    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({
            "message": "Database error occurred"
        }), 500





@app.route("/api/admin/slots", methods=["GET"])
@role_required("admin")
def get_all_slots():

    try:
        slots = ExaminationSlot.query.order_by(
            ExaminationSlot.date.desc(),
            ExaminationSlot.start_time.desc()
        ).all()

        slot_list = []

        for slot in slots:

            active_bookings = Booking.query.filter(
                Booking.slot_id == slot.id,
                Booking.status != "Cancelled"
            ).count()

            slot_list.append({
                "id": slot.id,

                "examination_id": slot.examination_id,
                "examination_name": slot.examination.examination_name,

                "examiner_id": slot.examiner_id,
                "examiner_name": (
                    slot.examiner.name if slot.examiner else None
                ),

                "date": slot.date.isoformat(),
                "start_time": slot.start_time.isoformat(),
                "end_time": slot.end_time.isoformat(),

                "max_student_capacity": slot.max_student_capacity,
                "available_seats": slot.available_seats,
                "booked_students": active_bookings,

                "status": slot.status
            })



        return jsonify({
            "slots": slot_list
        }), 200

    except SQLAlchemyError:
        db.session.rollback()

        return jsonify({
            "message": "Database error occurred"
        }), 500







def send_examiner_credentials(name,email,temporary_password):

    message = Message(
        subject="Your Examination Portal Account",
        recipients=[email]

    )

    message.body = f"""

Hello {name},

Your examiner account has been created successfully.



Login Details:

Email: {email}
Temporary Password: {temporary_password}


Please log in to the Examination Management Portal.

You will be required to change your temporary password
before accessing your examiner dashboard.

Regards,
Examination Management Portal

"""

    mail.send(message)






@app.route("/api/examiner/change-password", methods=["POST"])
@jwt_required()
def change_examiner_password():

    examiner_id = int(get_jwt_identity())




    user = User.query.get(examiner_id)

    if not user:
        return jsonify({"message": "User not found"}), 404

    

    if user.role != "examiner":
        return jsonify({"message": "Only examiners can change password"}), 403
    

    examiner_profile = ExaminerProfile.query.filter_by(
        examiner_id=examiner_id
    ).first()



    if not examiner_profile:
        return jsonify({"message": "Examiner profile not found"}), 404

    if (examiner_profile.status or "").strip().lower() != "active":
        return jsonify({"message": "Your examiner account is deactivated"}), 403

    if not examiner_profile.must_change_password:
        return jsonify({"message": "Password has already been changed"}), 400

    

    data = request.get_json()



    if not data or not data.get("new_password"):
        return jsonify({"message": "New password is required"}), 400

    new_password = data["new_password"]

    


    user.password_hash = generate_password_hash(new_password)

    examiner_profile.must_change_password = False

    db.session.commit()

    access_token = create_access_token(
        identity=str(user.id),
        additional_claims={
            "role": user.role,
            "must_change_password": False
        }
    )

    return jsonify({
        "message": "Password changed successfully",
        "access_token": access_token,
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role,
            "must_change_password": False
        }
    }), 200












@app.route("/api/examiner/dashboard", methods=["GET"])
@role_required("examiner")
def examiner_dashboard():
    examiner_id = int(get_jwt_identity())

    try:
        examinations = Examination.query.filter_by(examiner_id=examiner_id).all()
        total_examinations = len(examinations)
        exam_ids = [exam.id for exam in examinations]

        slots = (
            ExaminationSlot.query.filter(
                ExaminationSlot.examiner_id == examiner_id,
                ExaminationSlot.examination_id.in_(exam_ids),
            )
            .order_by(ExaminationSlot.date.desc())
            .all()
            if exam_ids else []
        )
        total_slots = len(slots)
        slot_ids = [slot.id for slot in slots]

        active_bookings = (
            Booking.query.filter(
                Booking.slot_id.in_(slot_ids),
                ~Booking.status.ilike("cancelled"),
            ).all()
            if slot_ids else []
        )

        total_students = len({booking.student_id for booking in active_bookings})
        pending_evaluations = sum(
            1 for booking in active_bookings
            if not Evaluation.query.filter_by(booking_id=booking.id).first()
        )

        examination_list = []

        for examination in examinations:
            examination_list.append({
                "id": examination.id,
                "examination_name": examination.examination_name,
                "examination_type": examination.examination_type,
                "course_name": examination.course.course_name,
                "duration": examination.duration,
                "maximum_marks": examination.maximum_marks,
                "status": examination.status
            })

        slot_list = []

        for slot in slots:
            booked_students = sum(
                1 for booking in active_bookings if booking.slot_id == slot.id
            )

            slot_list.append({
                "id": slot.id,
                "examination_id": slot.examination_id,
                "examination_name": slot.examination.examination_name,
                "date": slot.date.isoformat(),
                "start_time": slot.start_time.isoformat(),
                "end_time": slot.end_time.isoformat(),
                "max_student_capacity": slot.max_student_capacity,
                "booked_students": booked_students,
                "available_seats": slot.available_seats,
                "status": slot.status
            })

        return jsonify({
            "message": "Examiner dashboard data fetched successfully",
            "statistics": {
                "total_examinations": total_examinations,
                "total_slots": total_slots,
                "total_students": total_students,
                "pending_evaluations": pending_evaluations
            },
            "examinations": examination_list,
            "slots": slot_list
        }), 200

    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({
            "message": "Database error occurred"
        }), 500






@app.route("/api/examiner/examinations/<int:exam_id>/slots", methods= ["POST"])
@role_required("examiner")

def create_examiner_slot(exam_id):

    examiner_id = int(get_jwt_identity())

    data = request.get_json(silent=True)

    if not data :
        return jsonify({
            "message": "request body is required"
        }),400

    examination = db.session.get(Examination, exam_id)

    if not examination:
        return jsonify({
            "message": "Examination not found"
        }), 404

    if examination.examiner_id != examiner_id:
        return jsonify({
            "message": "Examination is not assigned to you"
        }), 403

    if (examination.status or "").strip().lower() == "completed":
        return jsonify({
            "message": "Cannot create slots for a completed examination"
        }), 403

    if not examination.slot_creation_open:
        return jsonify({
            "message": "Slot creation is currently closed"
        }), 403



    current_time = datetime.now()


    if not (examination.slot_creation_start <=  current_time <= examination.slot_creation_end):

        return jsonify({
            
            "message": "Slot creation period is not active"
        }), 403



    required_fields = [
        "date",
        "start_time",
        "end_time",
        "max_student_capacity"
    ]

    for field in required_fields:
        if field not in data or data[field] is None:
            return jsonify({
                "message": f"{field} is required"
            }), 400


    try:

        slot_date = datetime.strptime(data["date"], "%Y-%m-%d").date()

        start_time = datetime.strptime(data["start_time"], "%H:%M").time()

        end_time = datetime.strptime(data["end_time"], "%H:%M").time()


        capacity = int(data["max_student_capacity"])


    except (ValueError, TypeError):
        return jsonify({
            "message": "Invalid slot details"
        }), 400


    if start_time >= end_time:
        return jsonify({
            "message": "Start time must be before end time"
        }), 400


    
    if capacity <= 0:
        return jsonify({
            "message": "Capacity must be positive"
        }), 400


    slot_start = datetime.combine(slot_date, start_time)


    if slot_start <= examination.slot_booking_end:
        return jsonify({
            "message": "Examination slot must be after the booking period"
        }), 400



    slot = ExaminationSlot(
        examination_id=examination.id,
        examiner_id=examiner_id,
        date=slot_date,
        start_time=start_time,
        end_time=end_time,
        max_student_capacity=capacity,
        available_seats=capacity,
        status="Available"
    )

    try:
        db.session.add(slot)
        db.session.commit()


        delete_cached_pattern(f"{current_app.config['CACHE_KEY_PREFIX']}:student:examination-slots:exam:{exam_id}:*")





    except SQLAlchemyError:
        db.session.rollback()

        return jsonify({
            "message": "Database error occurred"
        }), 500

    return jsonify({
        "message": "Examination slot created successfully",
        "slot_id": slot.id
    }), 201






@app.route("/api/examiner/slots/<int:slot_id>", methods=["PUT"])
@role_required("examiner")
def update_examiner_slot(slot_id):

    examiner_id = int(get_jwt_identity())

    slot = db.session.get(ExaminationSlot, slot_id)

    if not slot:
        return jsonify({
            "message": "Slot not found"
        }), 404

    examination = db.session.get(
        Examination,
        slot.examination_id
    )

    if not examination:
        return jsonify({
            "message": "Examination not found"
        }), 404

    if slot.examiner_id != examiner_id or examination.examiner_id != examiner_id:
        return jsonify({
            "message": "You are not authorized to modify this slot"
        }), 403

    if (examination.status or "").strip().lower() == "completed" or (
        slot.status or ""
    ).strip().lower() in ("completed", "cancelled"):
        return jsonify({
            "message": "Completed or cancelled slots cannot be modified"
        }), 409

    if datetime.now() >= examination.slot_booking_start:
        return jsonify({
            "message": "Slot cannot be modified after booking starts"
        }), 400

    if Booking.query.filter_by(slot_id=slot.id).first():
        return jsonify({
            "message": "Cannot modify a slot with existing bookings"
        }), 400

    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "message": "Request body is required"
        }), 400

    required_fields = [
        "date",
        "start_time",
        "end_time",
        "max_student_capacity"
    ]

    for field in required_fields:
        if field not in data or data[field] is None:
            return jsonify({
                "message": f"{field} is required"
            }), 400

    try:
        slot_date = datetime.strptime(
            data["date"], "%Y-%m-%d"
        ).date()

        start_time = time.fromisoformat(
            data["start_time"]
        )

        end_time = time.fromisoformat(
            data["end_time"]
        )

        capacity = int(data["max_student_capacity"])

    except (ValueError, TypeError):
        return jsonify({
            "message": "Invalid slot details"
        }), 400

    if start_time >= end_time:
        return jsonify({
            "message": "Start time must be before end time"
        }), 400

    if capacity <= 0:
        return jsonify({
            "message": "Capacity must be positive"
        }), 400

    slot.date = slot_date
    slot.start_time = start_time
    slot.end_time = end_time
    slot.max_student_capacity = capacity
    slot.available_seats = capacity

    try:
        db.session.commit()


        delete_cached_pattern(f"{current_app.config['CACHE_KEY_PREFIX']}:student:examination-slots:exam:{slot.examination_id}:*")




    except SQLAlchemyError:
        db.session.rollback()

        return jsonify({
            "message": "Failed to update examination slot"
        }), 500

    return jsonify({
        "message": "Slot updated successfully"
    }), 200





@app.route("/api/examiner/slots/<int:slot_id>", methods=["DELETE"])
@role_required("examiner")
def delete_examiner_slot(slot_id):

    examiner_id = int(get_jwt_identity())

    slot = db.session.get(ExaminationSlot, slot_id)

    if not slot:
        return jsonify({"message": "Slot not found"}), 404

    examination = db.session.get(Examination, slot.examination_id)

    if not examination:
        return jsonify({"message": "Examination not found"}), 404

    if slot.examiner_id != examiner_id or examination.examiner_id != examiner_id:
        return jsonify({"message": "You are not authorized to delete this slot"}), 403

    if (examination.status or "").strip().lower() == "completed" or (
        slot.status or ""
    ).strip().lower() in ("completed", "cancelled"):
        return jsonify({
            "message": "Completed or cancelled slots cannot be deleted"
        }), 409

    if datetime.now() >= examination.slot_booking_start:
        return jsonify({
            "message": "Cannot delete slot after booking starts"
        }), 400

    booking = Booking.query.filter_by(slot_id=slot.id).first()

    if booking:
        return jsonify({
            "message": "Cannot delete a slot with existing bookings"
        }), 400

    try:
        db.session.delete(slot)
        db.session.commit()




        delete_cached_pattern(f"{current_app.config['CACHE_KEY_PREFIX']}:student:examination-slots:exam:{slot.examination_id}:*")






    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"message": "Failed to delete examination slot"}), 500

    return jsonify({
        "message": "Slot deleted successfully"
    }), 200





@app.route("/api/examiner/bookings", methods=["GET"])
@role_required("examiner")
def get_examiner_bookings():

    examiner_id = int(get_jwt_identity())

    try:
        bookings = (
            Booking.query.join(ExaminationSlot)
            .join(Examination)
            .filter(
                Examination.examiner_id == examiner_id,
                ExaminationSlot.examiner_id == examiner_id,
            )
            .order_by(ExaminationSlot.date.desc(), Booking.id.desc())
            .all()
        )

        booking_list = []

        for booking in bookings:

            evaluation = Evaluation.query.filter_by(
                booking_id=booking.id
            ).first()

            booking_list.append({
                "booking_id": booking.id,
                "student_id": booking.student.id,
                "student_name": booking.student.name,
                "student_email": booking.student.email,
                "examination_name": booking.slot.examination.examination_name,
                "slot_date": booking.slot.date.isoformat(),
                "start_time": booking.slot.start_time.strftime("%H:%M"),
                "end_time": booking.slot.end_time.strftime("%H:%M"),
                "booking_status": booking.status,
                "evaluation_status": evaluation.status if evaluation else "Pending"
            })

        return jsonify({
            "bookings": booking_list
        }), 200

    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({
            "message": "Database error occurred"
        }), 500





def get_eligible_booking_for_evaluation(booking_id, examiner_id):
    """Verify booking ownership, slot/examination eligibility, and evaluation uniqueness."""
    booking = db.session.get(Booking, booking_id)

    if not booking:
        return None, (jsonify({"message": "Booking not found"}), 404)

    slot = booking.slot
    examination = slot.examination if slot else None

    if not slot or not examination:
        return None, (jsonify({"message": "Slot or examination not found"}), 404)

    if slot.examiner_id != examiner_id or examination.examiner_id != examiner_id:
        return None, (
            jsonify({"message": "You are not authorized to evaluate this booking"}),
            403,
        )

    if (booking.status or "").lower() == "cancelled":
        return None, (jsonify({"message": "Cannot evaluate a cancelled booking"}), 400)

    if (
        (booking.status or "").lower() == "completed"
        or (slot.status or "").lower() in ("cancelled", "completed")
        or (examination.status or "").lower() == "completed"
    ):
        return None, (
            jsonify({"message": "This slot or examination is no longer eligible for evaluation"}),
            409,
        )

    existing_evaluation = Evaluation.query.filter_by(booking_id=booking.id).first()
    if existing_evaluation:
        return None, (jsonify({"message": "Student has already been evaluated"}), 409)

    return booking, None


@app.route("/api/examiner/bookings/<int:booking_id>/evaluate",methods=["GET"])
@role_required("examiner")
def get_evaluation_details(booking_id):

    examiner_id = int(get_jwt_identity())

    booking, error_response = get_eligible_booking_for_evaluation(booking_id, examiner_id)
    if error_response:
        return error_response

    examination = booking.slot.examination


    rubrics = ExaminationRubric.query.filter_by(
        examination_id=examination.id
    ).all()



    rubric_list = []


    for rubric in rubrics:
        rubric_list.append({
            "rubric_id": rubric.id,
            "criterion_name": rubric.criterion_name,
            "max_marks": rubric.max_marks,
            "weightage": rubric.weightage,
            "description": rubric.description
        })


    return jsonify({
        "booking": {
            "booking_id": booking.id,
            "student_id": booking.student.id,
            "student_name": booking.student.name,
            "student_email": booking.student.email,
            "examination_name": examination.examination_name,
            "maximum_marks": examination.maximum_marks
        },
        "rubrics": rubric_list
    }), 200






@app.route(
    "/api/examiner/bookings/<int:booking_id>/evaluate",
    methods=["POST"]
)
@role_required("examiner")
def submit_evaluation(booking_id):

    examiner_id = int(get_jwt_identity())

    booking, error_response = get_eligible_booking_for_evaluation(booking_id, examiner_id)
    if error_response:
        return error_response



    data = request.get_json()



    if not data:
        return jsonify({"message": "Request body is required"}), 400

    marks = data.get("marks")
    remarks = data.get("remarks", "")

    if not isinstance(marks, list):
        return jsonify({"message": "Marks must be a list"}), 400

    if not isinstance(remarks, str):
        return jsonify({"message": "Remarks must be text"}), 400



    examination = booking.slot.examination



    rubrics = ExaminationRubric.query.filter_by(
        examination_id=examination.id
    ).all()

    if not rubrics:
        return jsonify({"message": "No rubrics configured"}), 400



    rubric_map = {rubric.id: rubric for rubric in rubrics}

    total_marks = 0
    submitted_ids = set()
    marks_to_save = []



    for item in marks:

        if not isinstance(item, dict):
            return jsonify({"message": "Invalid mark entry"}), 400

        try:
            rubric_id = int(item.get("rubric_id"))
            obtained = float(item.get("marks_obtained"))
        except (TypeError, ValueError):
            return jsonify({"message": "Invalid rubric ID or marks"}), 400

        if rubric_id not in rubric_map:
            return jsonify({"message": "Invalid rubric ID"}), 400

        if rubric_id in submitted_ids:
            return jsonify({"message": "Duplicate rubric submitted"}), 400

        rubric = rubric_map[rubric_id]

        if obtained < 0 or obtained > rubric.max_marks:
            return jsonify({
                "message": f"Marks must be between 0 and {rubric.max_marks}"
            }), 400

        submitted_ids.add(rubric_id)
        marks_to_save.append((rubric_id, obtained))
        total_marks += obtained



    if submitted_ids != set(rubric_map.keys()):
        return jsonify({
            "message": "Submit marks for every rubric"
        }), 400


    if total_marks > examination.maximum_marks:
        return jsonify({
            "message": "Total marks exceed examination maximum"
        }), 400


    evaluation = Evaluation(
        booking_id=booking.id,
        student_id=booking.student_id,
        examiner_id=examiner_id,
        total_marks=total_marks,
        remarks=remarks,
        evaluation_date=datetime.now(),
        status="Completed"
    )

    try:
        db.session.add(evaluation)
        db.session.flush()

        for rubric_id, marks_obtained in marks_to_save:
            db.session.add(
                EvaluationRubricMark(
                    evaluation_id=evaluation.id,
                    rubric_id=rubric_id,
                    marks_obtained=marks_obtained
                )
            )

        db.session.commit()

    except Exception:
        db.session.rollback()
        return jsonify({"message": "Failed to save evaluation"}), 500

    return jsonify({
        "message": "Evaluation submitted successfully",
        "evaluation_id": evaluation.id,
        "total_marks": total_marks
    }), 201







@app.route(
    "/api/examiner/examinations/<int:exam_id>/complete",
    methods=["PUT"]
)
@role_required("examiner")
def complete_examination(exam_id):

    examiner_id = int(get_jwt_identity())

    examination = Examination.query.filter_by(
        id=exam_id,
        examiner_id=examiner_id
    ).first()

    if not examination:
        return jsonify({
            "message": "Examination not found or not assigned to you"
        }), 404

    if examination.status.lower() == "completed":
        return jsonify({
            "message": "Examination is already completed"
        }), 400

    if datetime.now() <= examination.slot_booking_end:
        return jsonify({
            "message": "Cannot complete examination before booking period ends"
        }), 400

    exam_slots = ExaminationSlot.query.filter_by(examination_id=exam_id).all()
    slot_ids = [slot.id for slot in exam_slots]

    active_bookings = (
        Booking.query.filter(
            Booking.slot_id.in_(slot_ids),
            ~Booking.status.ilike("cancelled"),
        ).all()
        if slot_ids else []
    )

    if not active_bookings:
        return jsonify({
            "message": "Cannot complete an examination with no active bookings"
        }), 400

    pending_evaluations = sum(
        1 for booking in active_bookings
        if not Evaluation.query.filter_by(booking_id=booking.id).first()
    )

    if pending_evaluations > 0:
        return jsonify({
            "message": f"{pending_evaluations} student evaluation(s) are still pending"
        }), 400

    try:
        examination.status = "Completed"
        examination.slot_creation_open = False
        examination.booking_open = False

        for slot in exam_slots:
            if (slot.status or "").lower() != "cancelled":
                slot.status = "Completed"

        for booking in active_bookings:
            if (booking.status or "").lower() == "booked":
                booking.status = "Completed"

        db.session.commit()

        delete_cached_pattern(f"{current_app.config['CACHE_KEY_PREFIX']}:admin:examinations:*")
        delete_cached_pattern(f"{current_app.config['CACHE_KEY_PREFIX']}:student:examinations:*")
        delete_cached_pattern(f"{current_app.config['CACHE_KEY_PREFIX']}:student:examination-slots:exam:{exam_id}:*")

    except SQLAlchemyError:
        db.session.rollback()

        return jsonify({
            "message": "Failed to complete examination"
        }), 500

    return jsonify({
        "message": "Examination marked as completed successfully",
        "examination_id": examination.id,
        "status": examination.status
    }), 200






















VISIBLE_EXAM_STATUSES = ("booking open", "closed", "scheduled")


@app.route("/api/student/dashboard", methods=["GET"])
@role_required("student")
def student_dashboard():

    student_id = int(get_jwt_identity())

    try:
        student = User.query.filter_by(
            id=student_id,
            role="student"
        ).first()

        if not student:
            return jsonify({"message": "Student not found"}), 404

        now = datetime.now()
        today = now.date()
        visible_exam = func.lower(Examination.status).in_(VISIBLE_EXAM_STATUSES)





        available_examinations = Examination.query.filter(visible_exam).count()




        available_slots = ExaminationSlot.query.join(Examination).filter(
            visible_exam,
            ExaminationSlot.date >= today,
            ExaminationSlot.status.ilike("available"),
            ExaminationSlot.available_seats > 0
        ).count()





        booked_list = Booking.query.filter(
            Booking.student_id == student_id,
            Booking.status.ilike("booked")
        ).all()
        booked_slots = len(booked_list)




        upcoming_bookings = [
            b for b in booked_list
            if (b.slot.examination.status or "").lower() in VISIBLE_EXAM_STATUSES
            and datetime.combine(b.slot.date, b.slot.start_time) >= now
        ]
        upcoming_bookings.sort(key=lambda b: (b.slot.date, b.slot.start_time))
        upcoming_examinations_count = len(upcoming_bookings)




        published_results = (
            Evaluation.query.join(Booking, Evaluation.booking_id == Booking.id)
            .join(ExaminationSlot)
            .join(Examination)
            .filter(
                Evaluation.student_id == student_id,
                Booking.student_id == student_id,
                Evaluation.status.ilike("completed"),
                Booking.status.ilike("completed"),
                Examination.status.ilike("completed"),
                Examination.results_published.is_(True)
            )
            .count()
        )

        upcoming_list = []



        for booking in upcoming_bookings[:5]:
            slot = booking.slot
            examination = slot.examination

            upcoming_list.append({
                "booking_id": booking.id,
                "examination_name": examination.examination_name,
                "course_name": examination.course.course_name,
                "date": slot.date.isoformat(),
                "start_time": slot.start_time.isoformat(),
                "end_time": slot.end_time.isoformat(),
                "examiner_name": (
                    slot.examiner.name if slot.examiner else None
                ),
                "booking_status": booking.status
            })




        return jsonify({
            "student": {
                "id": student.id,
                "name": student.name,
                "email": student.email
            },
            "statistics": {
                "available_examinations": available_examinations,
                "available_slots": available_slots,
                "upcoming_examinations": upcoming_examinations_count,
                "booked_slots": booked_slots,
                "published_results": published_results
            },
            "upcoming_examinations": upcoming_list
        }), 200

    except SQLAlchemyError:
        db.session.rollback()

        return jsonify({
            "message": "Database error occurred"
        }), 500








@app.route("/api/student/examinations", methods=["GET"])
@role_required("student")
def get_student_examinations():



    search = request.args.get("search", "").strip()
    course_id = request.args.get("course_id", "").strip()



    try:
        course_id = int(course_id) if course_id else None

        cache_key = (
            f"{current_app.config['CACHE_KEY_PREFIX']}:"
            f"student:examinations:"
            f"search:{search}:"
            f"course:{course_id if course_id is not None else 'all'}"
        )

        cached_data = get_cached_json(cache_key)

        if cached_data is not None:
            return jsonify(cached_data), 200




        visible_exam = func.lower(Examination.status).in_(VISIBLE_EXAM_STATUSES)
        query = Examination.query.join(Course).filter(visible_exam)

        if search:
            conditions = [
                Examination.examination_name.ilike(f"%{search}%"),
                Examination.examination_type.ilike(f"%{search}%"),
                Course.course_name.ilike(f"%{search}%"),
                Course.course_code.ilike(f"%{search}%")
            ]




            query = query.filter(or_(*conditions))

        if course_id is not None:
            query = query.filter(
                Examination.course_id == course_id
            )

        examinations = query.order_by(
            Examination.id.desc()
        ).all()

        examination_list = []




        for examination in examinations:
            examination_list.append({
                "id": examination.id,
                "examination_name": examination.examination_name,
                "examination_type": examination.examination_type,
                "course_id": examination.course_id,
                "course_name": examination.course.course_name,
                "course_code": examination.course.course_code,
                "duration": examination.duration,
                "maximum_marks": examination.maximum_marks,
                "examiner_name": (
                    examination.assigned_examiner.name
                    if examination.assigned_examiner else None
                ),
                "slot_booking_start": examination.slot_booking_start.isoformat(),
                "slot_booking_end": examination.slot_booking_end.isoformat(),
                "booking_open": examination.booking_open,
                "status": examination.status
            })



        courses = Course.query.join(Examination).filter(
            visible_exam
        ).distinct().order_by(
            Course.course_name
        ).all()

        course_list = [
            {
                "id": course.id,
                "course_name": course.course_name,
                "course_code": course.course_code
            }
            for course in courses
        ]

        response_data = {
            "examinations": examination_list,
            "courses": course_list
        }



        set_cached_json(
            cache_key,
            response_data,
            current_app.config["CACHE_TTL_STUDENT_EXAMINATIONS"]
        )

        return jsonify(response_data), 200

    except (ValueError, TypeError):
        return jsonify({"message": "Invalid course ID"}), 400

    

    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"message": "Database error occurred"}), 500










@app.route("/api/student/examinations/<int:exam_id>/slots", methods=["GET"])
@role_required("student")
def get_examination_slots(exam_id):

    current_date = datetime.now().date()



    cache_key = (
        f"{current_app.config['CACHE_KEY_PREFIX']}:"
        f"student:examination-slots:"
        f"exam:{exam_id}:"
        f"date:{current_date.isoformat()}"
    )

    cached_data = get_cached_json(cache_key)

    if cached_data is not None:
        return jsonify(cached_data), 200

    try:
        examination = Examination.query.filter(
            Examination.id == exam_id,
            func.lower(Examination.status).in_(VISIBLE_EXAM_STATUSES)
        ).first()

        if not examination:
            return jsonify({
                "message": "Examination not found or not available"
            }), 404

        slots = ExaminationSlot.query.filter(
            ExaminationSlot.examination_id == exam_id,
            ExaminationSlot.date >= current_date
        ).order_by(
            ExaminationSlot.date,
            ExaminationSlot.start_time
        ).all()

        slot_list = []

        for slot in slots:
            slot_list.append({
                "id": slot.id,
                "date": slot.date.isoformat(),
                "start_time": slot.start_time.isoformat(),
                "end_time": slot.end_time.isoformat(),
                "examiner_name": (
                    slot.examiner.name if slot.examiner else None
                ),
                "max_student_capacity": slot.max_student_capacity,
                "available_seats": slot.available_seats,
                "status": slot.status
            })

        response_data = {
            "examination_name": examination.examination_name,
            "slots": slot_list
        }

        set_cached_json(
            cache_key,
            response_data,
            current_app.config["CACHE_TTL_STUDENT_SLOTS"]
        )

        return jsonify(response_data), 200

    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({
            "message": "Database error occurred"
        }), 500










@app.route(
    "/api/student/slots/<int:slot_id>/book",
    methods=["POST"]
)
@role_required("student")
def book_examination_slot(slot_id):

    student_id = int(get_jwt_identity())

    try:
        slot = ExaminationSlot.query.get(slot_id)

        if not slot:
            return jsonify({
                "message": "Examination slot not found"
            }), 404

        examination = Examination.query.get(slot.examination_id)

        if not examination:
            return jsonify({
                "message": "Examination not found"
            }), 404



        current_time = datetime.now()

        if not examination.booking_open:
            return jsonify({"message": "Student booking is currently closed"}), 403

        

        if not (examination.slot_booking_start <= current_time <= examination.slot_booking_end):
            return jsonify({"message": "Booking period is not active"}), 403
        

        if (examination.status or "").strip().lower() not in ["booking open", "scheduled"]:
            return jsonify({"message": "This examination is not open for booking"}), 409

        

        if slot.status.lower() != "available":

            return jsonify({
                "message": "This slot is not available"
            }), 409
        



        if slot.available_seats <= 0:
            return jsonify({
                "message": "This slot is full"
            }), 409

        existing_booking = Booking.query.join(ExaminationSlot).filter(
            Booking.student_id == student_id,
            ExaminationSlot.examination_id == examination.id,
            ~Booking.status.ilike("cancelled")
        ).first()




        if existing_booking:
            return jsonify({
                "message": "You already have an active booking for this examination"
            }), 409





        booking = Booking(
            student_id=student_id,
            slot_id=slot.id,
            booking_date=current_time,
            status="Booked"
        )

        db.session.add(booking)

        slot.available_seats -= 1

        if slot.available_seats == 0:
            slot.status = "Full"

        db.session.commit()


        delete_cached_pattern(f"{current_app.config['CACHE_KEY_PREFIX']}:student:examination-slots:exam:{examination.id}:*")






        return jsonify({
            "message": "Examination slot booked successfully",
            "booking_id": booking.id,
            "available_seats": slot.available_seats,
            "status": booking.status
        }), 201


    
    except SQLAlchemyError:
        db.session.rollback()

        return jsonify({
            "message": "Database error occurred"
        }), 500






@app.route("/api/student/bookings", methods=["GET"])
@role_required("student")
def get_student_bookings():

    student_id = int(get_jwt_identity())

    try:
        bookings = Booking.query.filter_by(
            student_id=student_id
        ).order_by(
            Booking.booking_date.desc()
        ).all()

        booking_list = []



        for booking in bookings:

            slot = booking.slot
            examination = slot.examination

            booking_list.append({
                "id": booking.id,
                "slot_id": slot.id,

                "status": booking.status,
                "booking_status": booking.status,
                "examination_status": examination.status,

                "examination_name": examination.examination_name,
                "course_name": examination.course.course_name,

                "date": slot.date.isoformat(),
                "start_time": slot.start_time.isoformat(),
                "end_time": slot.end_time.isoformat(),

                "examiner_name": (
                    slot.examiner.name if slot.examiner else None
                ),

                "can_cancel": (
                    booking.status.lower() not in ["cancelled", "completed"]
                    and examination.status.lower() != "completed"
                    and datetime.now() < examination.slot_booking_end
                )
            })




        return jsonify({
            "bookings": booking_list
        }), 200


    except SQLAlchemyError:
        db.session.rollback()

        return jsonify({
            "message": "Database error occurred"
        }), 500








@app.route("/api/student/bookings/<int:booking_id>/cancel", methods=["PUT"])
@role_required("student")
def cancel_student_booking(booking_id):

    student_id = int(get_jwt_identity())

    booking = Booking.query.filter_by(
        id=booking_id,
        student_id=student_id
    ).first()



    if not booking:
        return jsonify({"error": "Booking not found"}), 404
    

    if booking.status.lower() == "cancelled":
        return jsonify({"error": "Booking is already cancelled"}), 409
    

    slot = booking.slot
    examination = slot.examination



    if booking.status.lower() == "completed":
        return jsonify({
            "error": "Completed bookings cannot be cancelled"
        }), 409



    if examination.status.lower() == "completed":
        return jsonify({
            "error": "Completed examinations cannot be cancelled"
        }), 409



    if datetime.now() >= examination.slot_booking_end:
        return jsonify({
            "error": "Booking cancellation deadline has passed"
        }), 403



    slot.available_seats = min(
        slot.available_seats + 1,
        slot.max_student_capacity
    )


    booking.status = "Cancelled"

    if slot.status.lower() == "full":
        slot.status = "Available"

    try:
        db.session.commit()


        delete_cached_pattern(f"{current_app.config['CACHE_KEY_PREFIX']}:student:examination-slots:exam:{examination.id}:*")



        return jsonify({
            "message": "Booking cancelled successfully"
        }), 200

    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Failed to cancel booking"}), 500










@app.route("/api/student/results", methods=["GET"])
@role_required("student")
def get_student_results():

    student_id = int(get_jwt_identity())

    try:
        results = (
            db.session.query(Evaluation, Examination, User)
            .join(Booking, Evaluation.booking_id == Booking.id)
            .join(ExaminationSlot)
            .join(Examination)
            .join(User, Evaluation.examiner_id == User.id)
            .filter(
                Evaluation.student_id == student_id,
                Booking.student_id == student_id,
                Evaluation.status.ilike("completed"),
                Booking.status.ilike("completed"),
                Examination.status.ilike("completed"),
                Examination.results_published.is_(True)
            )
            .order_by(Evaluation.evaluation_date.desc())
            .all()
        )

        result_list = []

        for evaluation, examination, examiner in results:
            rubric_rows = (
                db.session.query(EvaluationRubricMark, ExaminationRubric)
                .join(
                    ExaminationRubric,
                    EvaluationRubricMark.rubric_id == ExaminationRubric.id
                )
                .filter(EvaluationRubricMark.evaluation_id == evaluation.id)
                .all()
            )

            rubric_marks = []
            for rubric_mark, rubric in rubric_rows:
                rubric_marks.append({
                    "rubric_id": rubric.id,
                    "criterion_name": rubric.criterion_name,
                    "max_marks": rubric.max_marks,
                    "weightage": rubric.weightage,
                    "marks_obtained": rubric_mark.marks_obtained
                })

            result_list.append({
                "evaluation_id": evaluation.id,
                "examination_name": examination.examination_name,
                "course_name": examination.course.course_name,
                "total_marks": evaluation.total_marks,
                "maximum_marks": examination.maximum_marks,
                "remarks": evaluation.remarks,
                "evaluation_date": evaluation.evaluation_date.isoformat(),
                "examiner_name": examiner.name,
                "status": "Published",
                "rubric_marks": rubric_marks
            })

        return jsonify({
            "results": result_list
        }), 200

    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({
            "message": "Database error occurred"
        }), 500












@app.route("/api/student/export", methods=["POST"])
@role_required("student")
def request_student_export():

    student_id = int(get_jwt_identity())

    try:

        from tasks import generate_student_csv_export
        from celery_app import celery_app

        task = generate_student_csv_export.apply_async(
            args=[student_id]
        )

        redis_client = celery_app.backend.client

        redis_client.setex(
            f"csv-export-owner:{task.id}",
            86400,
            str(student_id)
        )

        return jsonify({
            "message": "CSV export requested successfully",
            "task_id": task.id,
            "status": "PENDING"
        }), 202

    except Exception:

        app.logger.exception(
            "Could not request CSV export for student %s",
            student_id
        )

        return jsonify({
            "message": "Could not request CSV export"
        }), 500





@app.route("/api/student/export/<string:task_id>", methods=["GET"])
@role_required("student")
def check_student_export(task_id):

    student_id = int(get_jwt_identity())

    try:

        from celery_app import celery_app

        redis_client = celery_app.backend.client

        owner_id = redis_client.get(
            f"csv-export-owner:{task_id}"
        )



        if owner_id is None or owner_id.decode() != str(student_id):
            return jsonify({
                "message": "Export task not found"
            }), 404

        task_result = celery_app.AsyncResult(task_id)



        response = {
            "task_id": task_id,
            "status": task_result.state
        }



        if task_result.state == "SUCCESS":

            response["message"] = "CSV export completed"
            response["download_url"] = (
                f"/api/student/export/{task_id}/download"
            )

        elif task_result.state == "FAILURE":

            response["message"] = "CSV export failed"

        else:


            response["message"] = "CSV export is processing"

        return jsonify(response), 200



    

    except Exception:

        app.logger.exception(
            "Could not check CSV export task %s",
            task_id
        )

        return jsonify({
            "message": "Could not check export status"
        }), 500





@app.route(
    "/api/student/export/<string:task_id>/download",
    methods=["GET"]
)
@role_required("student")
def download_student_export(task_id):

    student_id = int(get_jwt_identity())

    try:

        from celery_app import celery_app

        redis_client = celery_app.backend.client



        owner_id = redis_client.get(
            f"csv-export-owner:{task_id}"
        )



        if owner_id is None or owner_id.decode() != str(student_id):
            return jsonify({
                "message": "Export task not found"
            }), 404

        task_result = celery_app.AsyncResult(task_id)




        if task_result.state != "SUCCESS":
            return jsonify({
                "message": "CSV export is not ready yet"
            }), 409
        



        file_path = Path(
            task_result.result["file_path"]
        ).resolve()



        export_directory = Path(
            app.config.get("EXPORT_DIR", "/data/exports")
        ).resolve()


        if (
            file_path.parent != export_directory
            or file_path.suffix.lower() != ".csv"
            or not file_path.is_file()
        ):
            return jsonify({
                "message": "Export file not found"
            }), 404

        return send_file(
            file_path,
            mimetype="text/csv",
            as_attachment=True,
            download_name="examination_history.csv"
        )

    except Exception:

        app.logger.exception(
            "Could not download CSV export task %s",
            task_id
        )

        return jsonify({
            "message": "Could not download CSV export"
        }), 500












@app.route("/api/profile", methods=["PUT"])
@jwt_required()
def update_profile():

    user_id = int(get_jwt_identity())
    data = request.get_json() or {}

    name = data.get("name", "").strip()
    email = data.get("email", "").strip()

    if not name or not email:
        return jsonify({
            "message": "Name and email are required"
        }), 400

    user = User.query.get(user_id)

    if not user:
        return jsonify({
            "message": "User not found"
        }), 404

    existing_user = User.query.filter(
        User.email.ilike(email),
        User.id != user_id
    ).first()

    if existing_user:
        return jsonify({
            "message": "This email is already registered"
        }), 409

    try:
        user.name = name
        user.email = email

        db.session.commit()

        return jsonify({
            "message": "Profile updated successfully",
            "user": {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "role": user.role
            }
        }), 200

    except SQLAlchemyError:
        db.session.rollback()

        return jsonify({
            "message": "Database error occurred"
        }), 500









@app.route("/api/profile/password", methods=["PUT"])
@jwt_required()
def update_profile_password():

    user_id = int(get_jwt_identity())
    data = request.get_json() or {}

    current_password = data.get("current_password", "")
    new_password = data.get("new_password", "")

    if not current_password or not new_password:
        return jsonify({
            "message": "Current and new passwords are required"
        }), 400


    user = User.query.get(user_id)

    if not user:
        return jsonify({
            "message": "User not found"
        }), 404

    

    if not check_password_hash(user.password_hash, current_password):
        return jsonify({
            "message": "Current password is incorrect"
        }), 400


    if current_password == new_password:
        return jsonify({
            "message": "New password must be different"
        }), 400

    try:
        user.password_hash = generate_password_hash(new_password)

        db.session.commit()

        return jsonify({
            "message": "Password changed successfully"
        }), 200


    except SQLAlchemyError:
        db.session.rollback()

        return jsonify({
            "message": "Database error occurred"
        }), 500

















if __name__ == "__main__":
    app.run(
        host=app.config["FLASK_HOST"],
        port=app.config["FLASK_PORT"],
        debug=app.config["DEBUG"],
    )
