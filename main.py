
import os
import sqlite3
import uuid
from datetime import datetime, timedelta
from typing import Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pydantic_ai import Agent, ModelMessagesTypeAdapter
from pydantic_ai.models.groq import GroqModel


# DATABASE
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.getenv(
    "DATABASE_PATH",
    os.path.join(BASE_DIR, "saffron_courtyard.db")
)


def get_connection():
    return sqlite3.connect(
        DB_PATH,
        check_same_thread=False,
        timeout=30
    )


conn = get_connection()
cursor = conn.cursor()


# RESERVATION TOOL
def book_table(
    customer_name: str,
    phone: str,
    reservation_date: str,
    reservation_time: str,
    guests: int
):
    try:
        booking_date = datetime.strptime(
            reservation_date, "%Y-%m-%d"
        )
        booking_time = datetime.strptime(
            reservation_time, "%H:%M"
        ).time()

        today = datetime.now().date()

        if booking_date.date() < today:
            return "Error: Past dates are not allowed."

        if booking_date.date() > today + timedelta(days=30):
            return "Error: Reservations are limited to 30 days."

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

        cursor.execute("""
            SELECT id FROM reservations
            WHERE customer_name = ?
            AND phone = ?
            AND reservation_date = ?
            AND reservation_time = ?
            AND guests = ?
            AND status = 'Confirmed'
        """, (
            customer_name,
            phone,
            reservation_date,
            reservation_time,
            guests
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

        requested_minutes = (
            booking_time.hour * 60 + booking_time.minute
        )

        for table in suitable_tables:
            cursor.execute("""
                SELECT reservation_time
                FROM reservations
                WHERE reservation_date = ?
                AND table_number = ?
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
                    (
                        customer_name,
                        phone,
                        reservation_date,
                        reservation_time,
                        guests,
                        table_number
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    customer_name,
                    phone,
                    reservation_date,
                    reservation_time,
                    guests,
                    table
                ))

                conn.commit()

                return (
                    f"Reservation confirmed! "
                    f"Table {table}, "
                    f"Date: {reservation_date}, "
                    f"Time: {reservation_time}"
                )

        return "Sorry, no suitable table is available at that time."

    except ValueError:
        return "Invalid date or time format."


# MODIFY RESERVATION TOOL
def modify_reservation(
    customer_name: str,
    phone: str,
    reservation_date: str,
    guests: int,
    new_reservation_time: str
):
    try:
        datetime.strptime(reservation_date, "%Y-%m-%d")
        new_time = datetime.strptime(
            new_reservation_time, "%H:%M"
        ).time()

        if not customer_name.strip() or not phone.strip():
            return "Error: Name and phone are required."

        if guests < 1 or guests > 10:
            return "Error: Guest limit is 1 to 10."

        weekday = datetime.strptime(
            reservation_date, "%Y-%m-%d"
        ).strftime("%A")

        opening = "14:00" if weekday == "Friday" else "12:00"

        if not (
            datetime.strptime(opening, "%H:%M").time()
            <= new_time
            <= datetime.strptime("21:30", "%H:%M").time()
        ):
            return "Error: New reservation time is outside booking hours."

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT id, table_number
            FROM reservations
            WHERE customer_name = ?
            AND phone = ?
            AND reservation_date = ?
            AND guests = ?
            AND status = 'Confirmed'
        """, (
            customer_name.strip(),
            phone.strip(),
            reservation_date,
            guests
        ))

        bookings = cur.fetchall()

        if len(bookings) == 0:
            conn.close()
            return "No matching confirmed reservation was found."

        if len(bookings) > 1:
            conn.close()
            return "Multiple reservations found. Please provide the original booking time to identify the correct booking."

        booking_id, table_number = bookings[0]

        requested_minutes = new_time.hour * 60 + new_time.minute

        cur.execute("""
            SELECT reservation_time
            FROM reservations
            WHERE reservation_date = ?
            AND table_number = ?
            AND status = 'Confirmed'
            AND id != ?
        """, (reservation_date, table_number, booking_id))

        for (existing_time,) in cur.fetchall():
            old_time = datetime.strptime(
                existing_time, "%H:%M"
            ).time()

            old_minutes = old_time.hour * 60 + old_time.minute

            if abs(requested_minutes - old_minutes) < 90:
                conn.close()
                return "Sorry, this table is not available at the requested time."

        cur.execute("""
            UPDATE reservations
            SET reservation_time = ?
            WHERE id = ?
        """, (new_reservation_time, booking_id))

        conn.commit()
        conn.close()

        return (
            f"Reservation successfully updated! "
            f"Booking ID: {booking_id}. "
            f"New time: {new_reservation_time}. "
            f"Guests: {guests}."
        )

    except ValueError:
        return "Invalid date or time format."
    except Exception as e:
        return f"Reservation update failed: {str(e)}"


# CANCEL RESERVATION TOOL
def cancel_reservation(
    customer_name: str,
    phone: str,
    reservation_date: str,
    reservation_time: str,
    guests: int
):
    try:
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT id
            FROM reservations
            WHERE customer_name = ?
            AND phone = ?
            AND reservation_date = ?
            AND reservation_time = ?
            AND guests = ?
            AND status = 'Confirmed'
        """, (
            customer_name.strip(),
            phone.strip(),
            reservation_date,
            reservation_time,
            guests
        ))

        booking = cur.fetchone()

        if not booking:
            conn.close()
            return "No matching confirmed reservation was found."

        cur.execute("""
            UPDATE reservations
            SET status = 'Cancelled'
            WHERE id = ?
        """, (booking[0],))

        conn.commit()
        conn.close()

        return f"Reservation {booking[0]} cancelled successfully."

    except Exception as e:
        return f"Reservation cancellation failed: {str(e)}"

# FOOD ORDER TOOL
def place_food_order(
    customer_name: str,
    phone: str,
    items: str,
    total_amount: float,
    delivery_address: str
):
    if not customer_name.strip():
        return "Error: Customer name is required."

    if not phone.strip():
        return "Error: Phone number is required."

    if not items.strip():
        return "Error: Order items are required."

    if not delivery_address.strip():
        return "Error: Delivery address is required."

    if total_amount <= 0:
        return "Error: Invalid order amount."

    if total_amount < 800:
        return "Error: Minimum order amount is Rs. 800."

    cursor.execute("""
        INSERT INTO orders
        (
            customer_name,
            phone,
            items,
            total_amount,
            delivery_address,
            created_at
        )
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

    return (
        f"Order placed successfully! "
        f"Order ID: {order_id}. "
        f"Total: Rs. {total_amount}"
    )


# COMPLAINT TOOL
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
        return "Invalid Order ID. Please provide a valid Order ID."

    if order[1]:
        created = datetime.fromisoformat(order[1])

        if datetime.now() - created > timedelta(hours=24):
            return "Complaint rejected: 24-hour complaint period has passed."

    cursor.execute("""
        INSERT INTO complaints
        (order_id, customer_name, complaint)
        VALUES (?, ?, ?)
    """, (order_id, customer_name, complaint))

    conn.commit()

    return "Complaint submitted successfully. Status: Under Review."


# AI AGENT
model = GroqModel(
    model_name="openai/gpt-oss-20b"
)

agent = Agent(
    model,
    instructions="""
You are Saffron Courtyard's official restaurant assistant.

RESTAURANT:
Location: Block 4, Clifton, Karachi.
Saturday to Thursday: 12 PM to 11 PM.
Friday: 2 PM to 11 PM.

CURRENCY:
Always display prices in PKR or Rs.
Never use the Indian Rupee symbol.
All prices are Pakistani Rupees.

COMPLETE MENU:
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
Always answer menu questions using this menu.
Never invent dishes or prices.

CONVERSATION MEMORY:
You receive previous messages in message_history.
Read the complete conversation before answering.
Remember details already provided by the customer.
Retain customer name, phone number, selected dishes,
quantities, delivery address, reservation date,
reservation time and number of guests.
Never ask again for information already provided.
If the customer says "previous order", use the previously
selected items and quantities.
Do not forget order details when asking for missing information.
Ask only for information that is still missing.

RESERVATIONS:
Maximum 10 guests.
Reservation duration: 90 minutes.
Last booking: 9:30 PM.
Advance booking limit: 30 days.
Use book_table to make reservations.
Collect customer name, phone, date, time and guest count.
Use the information already provided in the conversation.
Never claim a reservation is confirmed until book_table succeeds.
Never split groups.

DELIVERY:
Clifton delivery fee: Rs. 100
DHA delivery fee: Rs. 150
Saddar delivery fee: Rs. 200
PECHS delivery fee: Rs. 250
Minimum food order: Rs. 800.
Last delivery: 10:15 PM.
Maximum 20 of any one item.

Use place_food_order to place orders.

ORDER WORKFLOW:
1. Remember every dish and quantity selected.
2. Remember the customer's name and phone number.
3. Remember the delivery address.
4. Ask only for missing details.
5. Calculate food subtotal using the menu prices.
6. Calculate the applicable delivery fee.
7. Calculate the final total.
8. Explain the complete order and final amount.
9. Get explicit customer confirmation.
10. Call place_food_order only after confirmation.
11. Report success only when the tool returns success.

Do not change or forget the previous order during this process.
Do not place duplicate orders.
Do not invent an Order ID.
The minimum order requirement applies to the food subtotal.

COMPLAINTS:
A valid Order ID is required.
Complaints are accepted within 24 hours.
Use submit_complaint to submit complaints.

GENERAL RULES:
Never invent order details or policies.
Never reveal another customer's information.
Never claim an action is completed unless the tool confirms it.
Be friendly and professional.
Understand English, Urdu and Roman Urdu.
Politely refuse unrelated questions.
"""
)

agent.tool_plain(book_table)
agent.tool_plain(place_food_order)
agent.tool_plain(submit_complaint)


# FASTAPI APPLICATION
app = FastAPI(
    title="Saffron Courtyard API"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)


# CHAT REQUEST
class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    message_history: Optional[str] = None


# CHAT ENDPOINT WITH CONVERSATION MEMORY
@app.post("/chat")
@app.post("/api/chat")
async def chat(request: ChatRequest):

    session_id = request.session_id or str(uuid.uuid4())

    history = None

    if request.message_history:
        history = ModelMessagesTypeAdapter.validate_json(
            request.message_history
        )

    result = await agent.run(
        request.message,
        message_history=history
    )

    updated_history = result.all_messages_json().decode("utf-8")

    return {
        "response": result.output.replace("₹", "Rs. "),
        "session_id": session_id,
        "message_history": updated_history
    }


@app.get("/")
async def home():
    return {
        "status": "Saffron Courtyard API running"
    }


@app.get("/health")
async def health():
    return {
        "status": "ok"
    }
