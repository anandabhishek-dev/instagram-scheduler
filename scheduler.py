
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.executors.pool import ThreadPoolExecutor
from datetime import datetime
from zoneinfo import ZoneInfo
import subprocess

from database import get_pending_messages, update_status
from browser import open_instagram_dm, close_browser


# -----------------------------------
# CONFIGURATION
# -----------------------------------

TIMEZONE = ZoneInfo("Asia/Kolkata")

scheduler = BackgroundScheduler(
    timezone=TIMEZONE,
    executors={
        "default": ThreadPoolExecutor(max_workers=1)
    }
)


# -----------------------------------
# MACOS NOTIFICATIONS
# -----------------------------------

def show_notification(title, message):

    def escape_applescript(value):
        return (
            str(value)
            .replace("\\", "\\\\")
            .replace('"', '\\"')
            .replace("\n", " ")
        )

    script = (
        f'display notification "{escape_applescript(message)}" '
        f'with title "{escape_applescript(title)}"'
    )

    subprocess.run(["osascript", "-e", script], check=False)


# -----------------------------------
# PROCESS SCHEDULED MESSAGE
# -----------------------------------


def notify_user(message_id, recipient, message):

    try:
        # Open Instagram and process the message
        page = open_instagram_dm(recipient, message)

        update_status(message_id, "Sent")

        # Show success notification
        show_notification(
            "Instagram Scheduler",
            f"Send action completed for @{recipient}!"
        )

        print(f"Message #{message_id} processed for @{recipient}")

    except Exception as error:

        update_status(message_id, "Error")

        # Show error notification
        show_notification(
            "Instagram Scheduler - Error",
            str(error)[:180]
        )

        print(f"Error processing message #{message_id}: {error}")


# -----------------------------------
# START SCHEDULER
# -----------------------------------

def start_scheduler():

    if not scheduler.running:
        scheduler.start()

    print("Scheduler started successfully!")


# -----------------------------------
# SCHEDULE MESSAGE
# -----------------------------------

def schedule_message(message_id, recipient, message, scheduled_time):

    if isinstance(scheduled_time, str):
        scheduled_time = datetime.fromisoformat(scheduled_time)

    if scheduled_time.tzinfo is None:
        scheduled_time = scheduled_time.replace(tzinfo=TIMEZONE)
    else:
        scheduled_time = scheduled_time.astimezone(TIMEZONE)

    scheduler.add_job(
        notify_user,
        trigger="date",
        run_date=scheduled_time,
        args=[message_id, recipient, message],
        id=f"message_{message_id}",
        replace_existing=True,
        misfire_grace_time=86400
    )

    print(f"Message #{message_id} scheduled for {scheduled_time}")


# -----------------------------------
# RESTORE PENDING MESSAGES
# -----------------------------------

def restore_pending_messages():

    messages = get_pending_messages()

    print(f"Found {len(messages)} pending messages.")

    for message_id, recipient, message, scheduled_time in messages:

        try:
            schedule_message(
                message_id,
                recipient,
                message,
                scheduled_time
            )

        except Exception as error:
            print(f"Could not restore message #{message_id}: {error}")

    print("Pending message restoration completed.")


# -----------------------------------
# CANCEL SCHEDULED MESSAGE
# -----------------------------------

def cancel_message(message_id):

    job_id = f"message_{message_id}"

    job = scheduler.get_job(job_id)

    if job:
        scheduler.remove_job(job_id)
        print(f"Cancelled scheduled job: {job_id}")
        return True

    return False
