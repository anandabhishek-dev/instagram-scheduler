
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from datetime import datetime

# Database functions
from database import (
    create_table,
    add_message,
    get_messages,
    get_message_by_id,
    edit_message,
    delete_message
)

# Scheduler functions
from scheduler import (
    start_scheduler,
    schedule_message,
    restore_pending_messages,
    cancel_message
)


# Flask application
app = Flask(__name__)
app.secret_key = "instagram-scheduler-local-key"


# -----------------------------------
# HOME ROUTE
# -----------------------------------

@app.route("/")
def home():

    messages = get_messages()

    return render_template(
        "index.html",
        messages=messages
    )


# -----------------------------------
# SCHEDULE NEW MESSAGE
# -----------------------------------

@app.route("/schedule", methods=["POST"])
def schedule():

    recipient = request.form.get(
        "recipient", ""
    ).strip().lstrip("@")

    message = request.form.get(
        "message", ""
    ).strip()

    scheduled_time = request.form.get(
        "scheduled_time", ""
    )

    if not recipient or not message or not scheduled_time:

        flash("Please fill in all fields.")

        return redirect(url_for("home"))

    try:

        delivery_time = datetime.fromisoformat(
            scheduled_time
        )

        if delivery_time <= datetime.now():

            flash("Please select a future date and time.")

            return redirect(url_for("home"))

        # Save message in database
        message_id = add_message(
            recipient,
            message,
            scheduled_time
        )

        # Register scheduled job
        schedule_message(
            message_id,
            recipient,
            message,
            delivery_time
        )

        flash("Message scheduled successfully!")

    except ValueError:

        flash("Invalid date or time.")

    except Exception as error:

        flash(f"Could not schedule message: {error}")

    return redirect(url_for("home"))


# -----------------------------------
# EDIT SCHEDULED MESSAGE
# -----------------------------------

@app.route("/edit/<int:message_id>", methods=["POST"])
def edit_scheduled_message(message_id):

    existing = get_message_by_id(message_id)

    if not existing or existing[4] != "Pending":

        flash("This message can no longer be edited.")

        return redirect(url_for("home"))

    recipient = request.form.get(
        "recipient", ""
    ).strip().lstrip("@")

    message = request.form.get(
        "message", ""
    ).strip()

    scheduled_time = request.form.get(
        "scheduled_time", ""
    )

    if not recipient or not message or not scheduled_time:

        flash("Please fill in all fields.")

        return redirect(url_for("home"))

    try:

        delivery_time = datetime.fromisoformat(
            scheduled_time
        )

        if delivery_time <= datetime.now():

            flash("Please select a future date and time.")

            return redirect(url_for("home"))

        # Update database
        updated = edit_message(
            message_id,
            recipient,
            message,
            scheduled_time
        )

        if updated:

            # Cancel old scheduled job
            cancel_message(message_id)

            # Register updated scheduled job
            schedule_message(
                message_id,
                recipient,
                message,
                delivery_time
            )

            flash("Message updated successfully!")

        else:

            flash("Message could not be updated.")

    except ValueError:

        flash("Invalid date or time.")

    except Exception as error:

        flash(f"Could not update message: {error}")

    return redirect(url_for("home"))


# -----------------------------------
# DELETE SCHEDULED MESSAGE
# -----------------------------------

@app.route("/delete/<int:message_id>", methods=["POST"])
def delete_scheduled_message(message_id):

    # Delete from database
    deleted = delete_message(message_id)

    if deleted:

        # Remove corresponding scheduler job
        cancel_message(message_id)

        flash("Scheduled message deleted successfully!")

    else:

        flash("Message not found or already processed.")

    return redirect(url_for("home"))


# -----------------------------------
# APPLICATION STARTUP
# -----------------------------------

if __name__ == "__main__":

    # Create database table
    create_table()

    # Start scheduler
    start_scheduler()

    # Restore pending messages
    restore_pending_messages()

    # Start Flask server
    app.run(host="127.0.0.1", port=5001, debug=False)