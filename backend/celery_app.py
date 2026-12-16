from pathlib import Path
from celery import Celery, Task
from app import app as flask_app

from celery.schedules import crontab


class FlaskTask(Task):

    abstract = True

    def __call__(self, *args, **kwargs):

        with flask_app.app_context():
            return self.run(*args, **kwargs)


beat_schedule_file = Path(
    flask_app.config.get("CELERY_BEAT_SCHEDULE_FILE", "/data/celerybeat-schedule")
)
beat_schedule_file.parent.mkdir(parents=True, exist_ok=True)

celery_app = Celery(
    "examination_management_portal",
    task_cls=FlaskTask,
    include=["tasks"]
)


celery_app.conf.update(

    broker_url=flask_app.config["CELERY_BROKER_URL"],

    result_backend=flask_app.config["CELERY_RESULT_BACKEND"],

    broker_connection_retry_on_startup=True,

    beat_schedule_filename=str(beat_schedule_file),


    

    task_serializer="json",

    accept_content=["json"],

    result_serializer="json",

    timezone=flask_app.config["APP_TIMEZONE"],

    enable_utc=True,

    beat_schedule={
        "send-daily-examination-reminders": {
            "task": "tasks.send_daily_exam_reminders",
            "schedule": crontab(
                hour=8,
                minute=0
            ),
        },

        "send-monthly-examination-report":{

            "task": "tasks.generate_monthly_exam_report",
            "schedule": crontab(
                day_of_month="1",
                hour=8,
                minute=0
            ),

            
            
        },

        




    }



)