
import sqlite3
import os

# Database configuration
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "messages.db")


# -----------------------------------
# DATABASE CONNECTION
# -----------------------------------

def get_connection():
    return sqlite3.connect(DB_NAME)


# -----------------------------------
# CREATE DATABASE TABLE
# -----------------------------------

def create_table():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scheduled_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            recipient TEXT NOT NULL,
            message TEXT NOT NULL,
            scheduled_time TEXT NOT NULL,
            status TEXT DEFAULT 'Pending'
        )
    """)

    conn.commit()
    conn.close()


# -----------------------------------
# ADD NEW MESSAGE
# -----------------------------------

def add_message(recipient, message, scheduled_time):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO scheduled_messages
        (recipient, message, scheduled_time)
        VALUES (?, ?, ?)
    """, (recipient, message, scheduled_time))

    message_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return message_id


# -----------------------------------
# GET ALL MESSAGES
# -----------------------------------

def get_messages():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM scheduled_messages
        ORDER BY scheduled_time
    """)

    messages = cursor.fetchall()

    conn.close()

    return messages


# -----------------------------------
# GET MESSAGE BY ID
# -----------------------------------

def get_message_by_id(message_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM scheduled_messages
        WHERE id = ?
    """, (message_id,))

    message = cursor.fetchone()

    conn.close()

    return message


# -----------------------------------
# EDIT PENDING MESSAGE
# -----------------------------------

def edit_message(message_id, recipient, message, scheduled_time):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE scheduled_messages
        SET recipient = ?,
            message = ?,
            scheduled_time = ?
        WHERE id = ? AND status = 'Pending'
    """, (recipient, message, scheduled_time, message_id))

    updated = cursor.rowcount > 0

    conn.commit()
    conn.close()

    return updated


# -----------------------------------
# DELETE PENDING MESSAGE
# -----------------------------------

def delete_message(message_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM scheduled_messages
        WHERE id = ? AND status = 'Pending'
    """, (message_id,))

    deleted = cursor.rowcount > 0

    conn.commit()
    conn.close()

    return deleted


# -----------------------------------
# UPDATE MESSAGE STATUS
# -----------------------------------

def update_status(message_id, status):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE scheduled_messages
        SET status = ?
        WHERE id = ?
    """, (status, message_id))

    conn.commit()
    conn.close()


# -----------------------------------
# GET PENDING MESSAGES
# -----------------------------------

def get_pending_messages():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, recipient, message, scheduled_time
        FROM scheduled_messages
        WHERE status = 'Pending'
        ORDER BY scheduled_time
    """)

    messages = cursor.fetchall()

    conn.close()

    return messages


# -----------------------------------
# DATABASE INITIALIZATION
# -----------------------------------

if __name__ == "__main__":

    create_table()

    print("Database ready!")
