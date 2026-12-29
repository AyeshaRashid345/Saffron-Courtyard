import os
import sqlite3
import uuid
from datetime import datetime, timedelta
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pydantic_ai import Agent, ModelMessagesTypeAdapter
from pydantic_ai.models.groq import GroqModel


# =========================================================
# 1. DATABASE
# =========================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.getenv(
    "DATABASE_PATH",
    os.path.join(BASE_DIR, "saffron_courtyard.db")
)


def get_connection():
    connection = sqlite3.connect(
        DB_PATH,
        check_same_thread=False,
        timeout=30
    )
    connection.row_factory = sqlite3.Row
    return connection


def add_column_if_missing(connection, table, column, definition):
    columns = [
        row["name"]
        for row in connection.execute(
            f"PRAGMA table_info({table})"
        ).fetchall()
    ]

    if column not in columns:
        connection.execute(
            f"ALTER TABLE {table} ADD COLUMN {column} {definition}"
        )


def initialize_database():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS reservations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            reservation_date TEXT NOT NULL,
            reservation_time TEXT NOT NULL,
            guests INTEGER NOT NULL,
            table_number INTEGER,
            status TEXT DEFAULT 'Confirmed'
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            items TEXT NOT NULL,
            total_amount REAL NOT NULL,
            delivery_address TEXT NOT NULL,
            created_at TEXT NOT NULL,
            status TEXT DEFAULT 'Received'
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            customer_name TEXT NOT NULL,
            complaint TEXT NOT NULL,
            status TEXT DEFAULT 'Under Review'
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT,
            role TEXT,
            message TEXT,
            created_at TEXT
        )
    """)

    # Add missing columns without deleting existing records.
    add_column_if_missing(conn, "reservations", "status",
                          "TEXT DEFAULT 'Confirmed'")

    add_column_if_missing(conn, "orders", "status",
                          "TEXT DEFAULT 'Received'")

    add_column_if_missing(conn, "complaints", "status",
                          "TEXT DEFAULT 'Under Review'")

    conn.commit()
    conn.close()


initialize_database()


# =========================================================
# 2. RESTAURANT POLICIES
# =========================================================

MENU = {
    "Chicken Corn Soup": 450,
    "Vegetable Spring Rolls (6)": 550,
    "Dahi Baray": 400,
    "Fish Fingers (8)": 950,
    "Chicken Karahi Half": 1400,
    "Mutton Karahi Half": 2600,
    "Chicken Biryani Single": 550,
    "Daal Makhani": 700,
    "Grilled Chicken with Vegetables": 1250,
    "Beef Burger with Fries": 900,
    "Vegetable Alfredo Pasta": 1100,
    "Chicken Tikka Quarter": 500,
    "Beef Seekh Kebab (4)": 900,
    "Malai Boti (8 pieces)": 950,
    "Tandoori Roti": 40,
    "Garlic Naan": 180,
    "Gulab Jamun (4)": 350,
    "Kheer": 300,
    "Brownie": 500,
    "Mint Margarita": 350,
    "Lassi": 300,
    "Soft Drink": 150,
    "Water": 80
}

DELIVERY_FEES = {
    "Clifton": 100,
    "DHA": 150,
    "Saddar": 200,
    "PECHS": 250
}


def validate_reservation_time(reservation_date, reservation_time):
    booking_date = datetime.strptime(
        reservation_date, "%Y-%m-%d"
    )
    booking_time = datetime.strptime(
        reservation_time, "%H:%M"
    ).time()

    today = datetime.now().date()

    if booking_date.date() < today:
        return None, "Past dates are not allowed."

    if booking_date.date() > today + timedelta(days=30):
        return None, "Reservations can only be made 30 days in advance."

    opening = "14:00" if booking_date.strftime("%A") == "Friday" else "12:00"

    if not (
        datetime.strptime(opening, "%H:%M").time()
        <= booking_time
        <= datetime.strptime("21:30", "%H:%M").time()
    ):
        return None, "Booking time is outside restaurant booking hours."

    return booking_time, None


def table_is_available(conn, reservation_date, reservation_time,
                       table_number, exclude_id=None):

    query = """
        SELECT id, reservation_time
        FROM reservations
        WHERE reservation_date = ?
        AND table_number = ?
        AND status = 'Confirmed'
    """

    params = [reservation_date, table_number]

    if exclude_id is not None:
        query += " AND id != ?"
        params.append(exclude_id)

    existing = conn.execute(query, params).fetchall()

    requested = datetime.strptime(
        reservation_time, "%H:%M"
    )

    for booking in existing:
        old_time = datetime.strptime(
            booking["reservation_time"], "%H:%M"
        )

        if abs((requested - old_time).total_seconds()) < 90 * 60:
            return False

    return True


# =========================================================
# 3. CREATE RESERVATION
# =========================================================

def book_table(
    customer_name: str,
    phone: str,
    reservation_date: str,
    reservation_time: str,
    guests: int
):
    try:
        if not customer_name.strip() or not phone.strip():
            return "Customer name and phone are required."

        if guests < 1 or guests > 10:
            return "Guest limit is 1 to 10."

        _, error = validate_reservation_time(
            reservation_date, reservation_time
        )

        if error:
            return error

        conn = get_connection()

        duplicate = conn.execute("""
            SELECT id FROM reservations
            WHERE customer_name = ?
            AND phone = ?
            AND reservation_date = ?
            AND reservation_time = ?
            AND guests = ?
            AND status = 'Confirmed'
        """, (
            customer_name, phone, reservation_date,
            reservation_time, guests
        )).fetchone()

        if duplicate:
            conn.close()
            return "This reservation already exists."

        table_sizes = {
            2: [1, 2, 3],
            4: [4, 5, 6, 7],
            6: [8, 9],
            10: [10]
        }

        suitable_tables = []

        for capacity, tables in table_sizes.items():
            if capacity >= guests:
                suitable_tables.extend(tables)

        for table in suitable_tables:
            if table_is_available(
                conn, reservation_date, reservation_time, table
            ):
                conn.execute("""
                    INSERT INTO reservations (
                        customer_name, phone, reservation_date,
                        reservation_time, guests, table_number, status
                    )
                    VALUES (?, ?, ?, ?, ?, ?, 'Confirmed')
                """, (
                    customer_name, phone, reservation_date,
                    reservation_time, guests, table
                ))

                conn.commit()
                conn.close()

                return (
                    f"Reservation confirmed! Table {table}. "
                    f"Date: {reservation_date}, "
                    f"Time: {reservation_time}, Guests: {guests}."
                )

        conn.close()
        return "Sorry, no suitable table is available at that time."

    except Exception as e:
        return f"Reservation error: {str(e)}"


# =========================================================
# 4. MODIFY RESERVATION
# =========================================================

def modify_reservation(
    customer_name: str,
    phone: str,
    reservation_date: str,
    current_reservation_time: str,
    new_reservation_time: str,
    guests: int
):
    try:
        if guests < 1 or guests > 10:
            return "Guest limit is 1 to 10."

        _, error = validate_reservation_time(
            reservation_date, new_reservation_time
        )

        if error:
            return error

        conn = get_connection()

        booking = conn.execute("""
            SELECT id, table_number
            FROM reservations
            WHERE customer_name = ?
            AND phone = ?
            AND reservation_date = ?
            AND reservation_time = ?
            AND guests = ?
            AND status = 'Confirmed'
        """, (
            customer_name, phone, reservation_date,
            current_reservation_time, guests
        )).fetchone()

        if not booking:
            conn.close()
            return "No matching confirmed reservation was found."

        booking_id = booking["id"]
        table_number = booking["table_number"]

        if not table_is_available(
            conn,
            reservation_date,
            new_reservation_time,
            table_number,
            exclude_id=booking_id
        ):
            conn.close()
            return "That new time is not available for your table."

        conn.execute("""
            UPDATE reservations
            SET reservation_time = ?
            WHERE id = ?
        """, (new_reservation_time, booking_id))

        conn.commit()
        conn.close()

        return (
            f"Reservation successfully modified! "
            f"Booking ID: {booking_id}. "
            f"New time: {new_reservation_time}."
        )

    except Exception as e:
        return f"Reservation modification error: {str(e)}"


# =========================================================
# 5. CANCEL RESERVATION
# =========================================================

def cancel_reservation(
    customer_name: str,
    phone: str,
    reservation_date: str,
    reservation_time: str,
    guests: int
):
    try:
        conn = get_connection()

        booking = conn.execute("""
            SELECT id FROM reservations
            WHERE customer_name = ?
            AND phone = ?
            AND reservation_date = ?
            AND reservation_time = ?
            AND guests = ?
            AND status = 'Confirmed'
        """, (
            customer_name, phone, reservation_date,
            reservation_time, guests
        )).fetchone()

        if not booking:
            conn.close()
            return "No matching confirmed reservation was found."

        conn.execute("""
            UPDATE reservations
            SET status = 'Cancelled'
            WHERE id = ?
        """, (booking["id"],))

        conn.commit()
        conn.close()

        return (
            f"Reservation {booking['id']} has been cancelled successfully."
        )

    except Exception as e:
        return f"Reservation cancellation error: {str(e)}"


# =========================================================
# 6. PLACE FOOD ORDER
# =========================================================

def place_food_order(
    customer_name: str,
    phone: str,
    items: str,
    total_amount: float,
    delivery_address: str
):
    try:
        if not customer_name.strip() or not phone.strip():
            return "Customer name and phone are required."

        if not items.strip() or not delivery_address.strip():
            return "Order items and delivery address are required."

        if total_amount < 800:
            return "Minimum food order amount is Rs. 800."

        conn = get_connection()

        cursor = conn.execute("""
            INSERT INTO orders (
                customer_name, phone, items,
                total_amount, delivery_address,
                created_at, status
            )
            VALUES (?, ?, ?, ?, ?, ?, 'Received')
        """, (
            customer_name,
            phone,
            items,
            total_amount,
            delivery_address,
            datetime.now().isoformat()
        ))

        order_id = cursor.lastrowid

        conn.commit()
        conn.close()

        return (
            f"Food order placed successfully! "
            f"Order ID: {order_id}. "
            f"Total: Rs. {total_amount}. Status: Received."
        )

    except Exception as e:
        return f"Food order error: {str(e)}"


# =========================================================
# 7. CHECK ORDER STATUS
# =========================================================

def check_order_status(order_id: int, phone: str):
    try:
        conn = get_connection()

        order = conn.execute("""
            SELECT id, items, total_amount, status, created_at
            FROM orders
            WHERE id = ? AND phone = ?
        """, (order_id, phone)).fetchone()

        conn.close()

        if not order:
            return "No order found with this Order ID and phone number."

        return (
            f"Order ID: {order['id']}\n"
            f"Items: {order['items']}\n"
            f"Total: Rs. {order['total_amount']}\n"
            f"Status: {order['status']}\n"
            f"Created: {order['created_at']}"
        )

    except Exception as e:
        return f"Order status error: {str(e)}"


# =========================================================
# 8. MODIFY FOOD ORDER
# =========================================================

def modify_food_order(
    order_id: int,
    phone: str,
    new_items: str,
    new_total_amount: float
):
    try:
        if new_total_amount < 800:
            return "Minimum food order amount is Rs. 800."

        conn = get_connection()

        order = conn.execute("""
            SELECT id, status FROM orders
            WHERE id = ? AND phone = ?
        """, (order_id, phone)).fetchone()

        if not order:
            conn.close()
            return "Order not found. Check your Order ID and phone."

        if order["status"] != "Received":
            conn.close()
            return "This order can no longer be modified."

        conn.execute("""
            UPDATE orders
            SET items = ?, total_amount = ?
            WHERE id = ?
        """, (new_items, new_total_amount, order_id))

        conn.commit()
        conn.close()

        return f"Order {order_id} modified successfully."

    except Exception as e:
        return f"Order modification error: {str(e)}"


# =========================================================
# 9. CANCEL FOOD ORDER
# =========================================================

def cancel_food_order(order_id: int, phone: str):
    try:
        conn = get_connection()

        order = conn.execute("""
            SELECT id, status FROM orders
            WHERE id = ? AND phone = ?
        """, (order_id, phone)).fetchone()

        if not order:
            conn.close()
            return "Order not found. Check your Order ID and phone."

        if order["status"] != "Received":
            conn.close()
            return "This order can no longer be cancelled."

        conn.execute("""
            UPDATE orders
            SET status = 'Cancelled'
            WHERE id = ?
        """, (order_id,))

        conn.commit()
        conn.close()

        return f"Order {order_id} cancelled successfully."

    except Exception as e:
        return f"Order cancellation error: {str(e)}"


# =========================================================
# 10. SUBMIT COMPLAINT
# =========================================================

def submit_complaint(
    order_id: int,
    customer_name: str,
    complaint: str
):
    try:
        conn = get_connection()

        order = conn.execute("""
            SELECT id, created_at
            FROM orders
            WHERE id = ?
        """, (order_id,)).fetchone()

        if not order:
            conn.close()
            return "Invalid Order ID. Please provide a valid Order ID."

        if order["created_at"]:
            created = datetime.fromisoformat(order["created_at"])

            if datetime.now() - created > timedelta(hours=24):
                conn.close()
                return "The 24-hour complaint period has passed."

        conn.execute("""
            INSERT INTO complaints (
                order_id, customer_name, complaint, status
            )
            VALUES (?, ?, ?, 'Under Review')
        """, (order_id, customer_name, complaint))

        conn.commit()
        conn.close()

        return "Complaint submitted successfully. Status: Under Review."

    except Exception as e:
        return f"Complaint error: {str(e)}"


# =========================================================
# 11. AI AGENT
# =========================================================

model = GroqModel(
    model_name="openai/gpt-oss-20b"
)

agent = Agent(
    model,
    instructions="""
You are the official AI restaurant assistant of Saffron Courtyard.

You must be friendly, professional, accurate and helpful.

LANGUAGE:
- Support English, Urdu and Roman Urdu.
- Reply in the language used by the customer.
- Keep replies clear and easy to understand.

RESTAURANT:
- Name: Saffron Courtyard.
- Location: Block 4, Clifton, Karachi.
- Saturday to Thursday: 12 PM to 11 PM.
- Friday: 2 PM to 11 PM.
- Currency: Pakistani Rupees (PKR).
- Always write Rs. Never use the ₹ symbol.

COMPLETE MENU AND PRICES:
Chicken Corn Soup: Rs. 450
Vegetable Spring Rolls (6): Rs. 550
Dahi Baray: Rs. 400
Fish Fingers (8): Rs. 950
Chicken Karahi Half: Rs. 1400
Mutton Karahi Half: Rs. 2600
Chicken Biryani Single: Rs. 550
Daal Makhani: Rs. 700
Grilled Chicken with Vegetables: Rs. 1250
Beef Burger with Fries: Rs. 900
Vegetable Alfredo Pasta: Rs. 1100
Chicken Tikka Quarter: Rs. 500
Beef Seekh Kebab (4): Rs. 900
Malai Boti (8 pieces): Rs. 950
Tandoori Roti: Rs. 40
Garlic Naan: Rs. 180
Gulab Jamun (4): Rs. 350
Kheer: Rs. 300
Brownie: Rs. 500
Mint Margarita: Rs. 350
Lassi: Rs. 300
Soft Drink: Rs. 150
Water: Rs. 80

MENU RULES:
- Use only the menu and prices above.
- Never invent dishes or prices.
- Calculate food totals carefully.
- Maximum 20 of any one menu item.

RESERVATIONS:
- Maximum 10 guests.
- Reservation duration is 90 minutes.
- Last booking time is 9:30 PM.
- Advance booking limit is 30 days.
- Friday opening for reservations is 2 PM.
- Other days reservation opening is 12 PM.
- Never split groups across tables.

For a NEW reservation:
1. Collect customer name.
2. Collect phone number.
3. Collect date in YYYY-MM-DD format.
4. Collect time in HH:MM format.
5. Collect number of guests.
6. Confirm details with customer.
7. Call book_table.
8. Never say confirmed unless the tool succeeds.

For MODIFYING an EXISTING reservation:
1. Ask for name, phone, reservation date, original booking time,
   new requested time and guest count.
2. Confirm the details with the customer.
3. Call modify_reservation with all details.
4. Do not use book_table for an existing reservation.
5. Never claim modification succeeded unless the tool confirms it.

For CANCELLING a reservation:
1. Collect name, phone, date, booking time and guest count.
2. Confirm cancellation with the customer.
3. Call cancel_reservation.
4. Never claim cancellation succeeded unless the tool confirms it.

DELIVERY:
- Clifton delivery fee: Rs. 100.
- DHA delivery fee: Rs. 150.
- Saddar delivery fee: Rs. 200.
- PECHS delivery fee: Rs. 250.
- Minimum food order: Rs. 800.
- Last delivery time: 10:15 PM.
- Maximum 20 of any one item.

For a NEW FOOD ORDER:
1. Collect customer name and phone.
2. Collect items and quantities.
3. Calculate food subtotal using exact menu prices.
2. Ask delivery area/address.
3. Add the correct delivery fee to the food subtotal.
4. Confirm the complete order and total with customer.
5. Call place_food_order.
6. Never claim an order was placed unless the tool succeeds.

For ORDER STATUS:
- Ask for Order ID and phone number.
- Call check_order_status.
- Never reveal another customer's order information.

For MODIFYING AN ORDER:
- Ask for Order ID and phone number.
- Ask for updated items and quantities.
- Confirm the updated order.
- Call modify_food_order.
- Only orders with Received status can be modified.

For CANCELLING AN ORDER:
- Ask for Order ID and phone number.
- Confirm cancellation.
- Call cancel_food_order.

COMPLAINTS:
- Collect Order ID, customer name and complaint.
- Call submit_complaint.
- Never claim success unless the tool confirms it.

IMPORTANT:
- Never invent booking IDs or order IDs.
- Never expose another customer's private information.
- Ask for missing information.
- Do not promise email confirmations.
- Politely refuse unrelated questions.
"""
)


# Register agent tools
agent.tool_plain(book_table)
agent.tool_plain(modify_reservation)
agent.tool_plain(cancel_reservation)
agent.tool_plain(place_food_order)
agent.tool_plain(modify_food_order)
agent.tool_plain(cancel_food_order)
agent.tool_plain(check_order_status)
agent.tool_plain(submit_complaint)


# FastAPI application
app = FastAPI(
    title="Saffron Courtyard API",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    message_history: Optional[str] = None


def save_chat_message(session_id, role, message):
    try:
        conn = get_connection()
        conn.execute("""
            INSERT INTO chat_history
            (session_id, role, message, created_at)
            VALUES (?, ?, ?, ?)
        """, (
            session_id,
            role,
            message,
            datetime.now().isoformat()
        ))
        conn.commit()
        conn.close()
    except Exception as e:
        print("Chat history error:", repr(e))


@app.get("/")
async def home():
    return {
        "status": "Saffron Courtyard API running",
        "version": "2.0.0"
    }


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/chat")
@app.post("/api/chat")
async def chat(request: ChatRequest):

    if not request.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    session_id = request.session_id or str(uuid.uuid4())

    try:
        history = None

        if request.message_history:
            history = ModelMessagesTypeAdapter.validate_json(
                request.message_history
            )

        save_chat_message(
            session_id, "user", request.message
        )

        result = await agent.run(
            request.message,
            message_history=history
        )

        response_text = str(result.output)

        updated_history = result.all_messages_json().decode("utf-8")

        save_chat_message(
            session_id, "assistant", response_text
        )

        return {
            "response": response_text,
            "session_id": session_id,
            "message_history": updated_history
        }

    except Exception as e:
        print("CHAT API ERROR:", repr(e))
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
