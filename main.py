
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

def book_table(customer_name: str, phone: str, reservation_date: str,
               reservation_time: str, guests: int):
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

        if not (datetime.strptime(opening, "%H:%M").time()
                <= booking_time
                <= datetime.strptime("21:30", "%H:%M").time()):
            return "Error: Booking time is outside allowed hours."

        cursor.execute("""
            SELECT id FROM reservations
            WHERE customer_name = ? AND phone = ?
            AND reservation_date = ? AND reservation_time = ?
            AND guests = ? AND status = 'Confirmed'
        """, (customer_name, phone, reservation_date, reservation_time, guests))

        if cursor.fetchone():
            return "This reservation already exists. No duplicate was created."

        table_sizes = {2: [1, 2, 3], 4: [4, 5, 6, 7], 6: [8, 9], 10: [10]}
        suitable_tables = []

        for capacity, tables in table_sizes.items():
            if capacity >= guests:
                suitable_tables.extend(tables)

        requested_minutes = booking_time.hour * 60 + booking_time.minute

        for table in suitable_tables:
            cursor.execute("""
                SELECT reservation_time FROM reservations
                WHERE reservation_date = ? AND table_number = ?
                AND status = 'Confirmed'
            """, (reservation_date, table))

            available = True
            for (existing_time,) in cursor.fetchall():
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
                """, (customer_name, phone, reservation_date,
                      reservation_time, guests, table))
                conn.commit()
                return (f"Reservation confirmed! Table {table}, "
                        f"Date: {reservation_date}, Time: {reservation_time}")

        return "Sorry, no suitable table is available at that time."

    except ValueError:
        return "Invalid date or time format."


def place_food_order(customer_name: str, phone: str, items: str,
                     total_amount: float, delivery_address: str):
    if total_amount <= 0:
        return "Error: Invalid order amount."
    if total_amount < 800:
        return "Error: Minimum order amount is Rs. 800."

    cursor.execute("""
        INSERT INTO orders
        (customer_name, phone, items, total_amount,
         delivery_address, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (customer_name, phone, items, total_amount,
          delivery_address, datetime.now().isoformat()))

    conn.commit()
    order_id = cursor.lastrowid
    return f"Order placed successfully! Order ID: {order_id}. Total: Rs. {total_amount}"


def submit_complaint(order_id: str, customer_name: str, complaint: str):
    cursor.execute("SELECT id, created_at FROM orders WHERE id = ?", (order_id,))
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


# AI AGENT
model = GroqModel(model_name="openai/gpt-oss-20b")

agent = Agent(
    model,
    instructions="""
You are Saffron Courtyard's official restaurant assistant.

RESTAURANT:
Location: Block 4, Clifton, Karachi.
Saturday to Thursday: 12 PM to 11 PM.
Friday: 2 PM to 11 PM.

COMPLETE MENU (PKR):
Chicken Corn Soup: 450
Vegetable Spring Rolls (6): 550
Dahi Baray: 400
Fish Fingers (8): 950
Chicken Karahi Half: 1400
Mutton Karahi Half: 2600
Chicken Biryani Single: 550
Daal Makhani: 700
Grilled Chicken with Vegetables: 1250
Beef Burger with Fries: 900
Vegetable Alfredo Pasta: 1100
Chicken Tikka Quarter: 500
Beef Seekh Kebab (4): 900
Malai Boti (8 pieces): 950
Tandoori Roti: 40
Garlic Naan: 180
Gulab Jamun (4): 350
Kheer: 300
Brownie: 500
Mint Margarita: 350
Lassi: 300
Soft Drink: 150
Water: 80

MENU RULES:
Always answer menu questions using the menu above.
Show prices in PKR.
Never invent prices or dishes.

RESERVATIONS:
Maximum 10 guests.
Duration 90 minutes.
Last booking 9:30 PM.
Advance booking limit 30 days.
Use book_table for reservations.
Never split groups.

DELIVERY:
Clifton: Rs. 100
DHA: Rs. 150
Saddar: Rs. 200
PECHS: Rs. 250
Minimum order Rs. 800.
Last delivery 10:15 PM.
Maximum 20 of any one item.
Use place_food_order for orders.
Calculate totals using menu prices.
Get customer confirmation before placing an order.

COMPLAINTS:
Valid Order ID required.
Complaints within 24 hours.
Use submit_complaint for complaints.

Never invent order details or policies.
Never reveal another customer's information.
Never claim an action is completed unless the tool confirms it.
Politely refuse unrelated questions.
Be friendly and professional.
"""
)

agent.tool_plain(book_table)
agent.tool_plain(place_food_order)
agent.tool_plain(submit_complaint)


# FASTAPI APPLICATION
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
