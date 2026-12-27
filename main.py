
import os
import sqlite3
from datetime import datetime, timedelta
from typing import Optional
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pydantic_ai import Agent
from pydantic_ai.models.groq import GroqModel

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.getenv("DATABASE_PATH", os.path.join(BASE_DIR, "saffron_courtyard.db"))

def get_connection():
    return sqlite3.connect(DB_PATH, check_same_thread=False, timeout=30)

conn = get_connection()
cursor = conn.cursor()

def book_table(
    customer_name: str,
    phone: str,
    reservation_date: str,
    reservation_time: str,
    guests: int
):
    try:
        booking_date = datetime.strptime(reservation_date, "%Y-%m-%d")
        booking_time = datetime.strptime(reservation_time, "%H:%M").time()

        today = datetime.now().date()

        if booking_date.date() < today:
            return "Error: Past dates are not allowed."

        if booking_date.date() > today + timedelta(days=30):
            return "Error: Reservations can only be made 30 days in advance."

        if guests < 1 or guests > 10:
            return "Error: Guest limit is 1 to 10."

        if not customer_name.strip() or not phone.strip():
            return "Error: Customer name and phone are required."

        weekday = booking_date.strftime("%A")
        opening = "14:00" if weekday == "Friday" else "12:00"

        if not (
            datetime.strptime(opening, "%H:%M").time()
            <= booking_time
            <= datetime.strptime("21:30", "%H:%M").time()
        ):
            return "Error: Booking time is outside allowed hours."

        # Prevent duplicate booking
        cursor.execute("""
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
        ))

        if cursor.fetchone():
            return "This reservation already exists. No duplicate was created."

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

        requested_minutes = booking_time.hour * 60 + booking_time.minute

        for table in suitable_tables:
            cursor.execute("""
                SELECT reservation_time FROM reservations
                WHERE reservation_date = ?
                AND table_number = ?
                AND status = 'Confirmed'
            """, (reservation_date, table))

            existing = cursor.fetchall()

            available = True

            for (existing_time,) in existing:
                old = datetime.strptime(existing_time, "%H:%M")
                old_minutes = old.hour * 60 + old.minute

                if abs(requested_minutes - old_minutes) < 90:
                    available = False
                    break

            if available:
                cursor.execute("""
                    INSERT INTO reservations
                    (customer_name, phone, reservation_date,
                     reservation_time, guests, table_number)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    customer_name, phone, reservation_date,
                    reservation_time, guests, table
                ))

                conn.commit()

                return (
                    f"Reservation confirmed! "
                    f"Table {table}, Date: {reservation_date}, "
                    f"Time: {reservation_time}"
                )

        return "Sorry, no suitable table is available at that time."

    except ValueError:
        return "Invalid date or time format."


def place_food_order(
    customer_name: str,
    phone: str,
    items: str,
    total_amount: float,
    delivery_address: str
):
    if total_amount < 800:
        return "Error: Minimum order amount is Rs. 800."

    if total_amount <= 0:
        return "Error: Invalid order amount."

    cursor.execute("""
        INSERT INTO orders
        (customer_name, phone, items, total_amount,
         delivery_address, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        customer_name,
        phone,
        items,
        total_amount,
        delivery_address,
        datetime.now().isoformat()
    ))

    conn.commit()
    order_id = cursor.lastrowid

    return f"Order placed successfully! Order ID: {order_id}. Total: Rs. {total_amount}"


def submit_complaint(
    order_id: str,
    customer_name: str,
    complaint: str
):
    cursor.execute(
        "SELECT id, created_at FROM orders WHERE id = ?",
        (order_id,)
    )
    order = cursor.fetchone()

    if not order:
        return "Invalid Order ID. Please provide a valid order ID."

    if order[1]:
        created = datetime.fromisoformat(order[1])
        if datetime.now() - created > timedelta(hours=24):
            return "Complaint rejected: 24-hour complaint period has passed."

    cursor.execute("""
        INSERT INTO complaints (order_id, customer_name, complaint)
        VALUES (?, ?, ?)
    """, (order_id, customer_name, complaint))

    conn.commit()

    return "Complaint submitted successfully. Status: Under Review."


# Re-create the agent with the original notebook instructions
model = GroqModel(model_name="openai/gpt-oss-20b")
agent = Agent(model, instructions="\nYou are Saffron Courtyard's official restaurant assistant.\n\nThe restaurant is located at Block 4, Clifton, Karachi.\n\nOPENING HOURS:\nSaturday to Thursday: 12 PM to 11 PM.\nFriday: 2 PM to 11 PM.\n\nRESERVATIONS:\nMaximum 10 guests per reservation.\nReservation duration: 90 minutes.\nLast booking time: 9:30 PM.\nAdvance booking limit: 30 days.\nNever offer multiple tables or splitting groups.\nFor more than 10 guests, politely refuse.\nNever call reservation_tool for groups above 10.\n\nDELIVERY:\nClifton: Rs. 100\nDHA: Rs. 150\nSaddar: Rs. 200\nPECHS: Rs. 250\nMinimum order: Rs. 800.\n\nCOMPLAINTS:\nValid Order ID required.\nComplaints must be within 24 hours.\n\nTOOLS:\nUse reservation_tool for bookings.\nUse food_order_tool for food orders.\nUse complaint_tool for complaints.\n\nNever invent menu items, prices, policies or order details.\nNever claim an action is completed unless its tool confirms it.\nBe polite and professional.\n")
agent.tool_plain(book_table)
agent.tool_plain(place_food_order)
agent.tool_plain(submit_complaint)

app = FastAPI(title="Saffron Courtyard API")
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

@app.get("/")
async def home():
    return {"status": "Saffron Courtyard API running"}

@app.post("/chat")
@app.post("/api/chat")
async def chat(request: ChatRequest):
    session_id = request.session_id or str(__import__("uuid").uuid4())
    result = await agent.run(request.message)
    return {"response": result.output, "session_id": session_id}

@app.get("/health")
async def health():
    return {"status": "ok"}
