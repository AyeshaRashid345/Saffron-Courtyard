# Saffron Courtyard – AI Restaurant Assistant

An AI-powered restaurant assistant built using Pydantic AI, Groq, FastAPI, React and SQLite.

## Features
- AI-powered restaurant conversations
- Table reservation management
- Food ordering
- Customer complaint handling
- Restaurant information and policies
- Chat history with session IDs
- SQLite database storage
- CSV data export

## Technology Stack
- Python
- Pydantic AI
- Groq (openai/gpt-oss-20b)
- FastAPI
- React
- Vite
- SQLite

## AI Tools
1. reservation_tool – Handles table reservations.
2. food_order_tool – Handles food orders.
3. complaint_tool – Handles customer complaints.

## Restaurant Policies
- Location: Block 4, Clifton, Karachi
- Saturday–Thursday: 12 PM–11 PM
- Friday: 2 PM–11 PM
- Maximum reservation: 10 guests
- Reservation duration: 90 minutes
- Advance booking: 30 days
- Minimum delivery order: Rs. 800

## Delivery Charges
| Area | Charges |
|---|---:|
| Clifton | Rs. 100 |
| DHA | Rs. 150 |
| Saddar | Rs. 200 |
| PECHS | Rs. 250 |

## Architecture
React + Vite Frontend
       |
       v
FastAPI Backend
       |
       v
Pydantic AI Agent
       |
       v
Groq LLM
       |
       v
Restaurant Tools
       |
       v
SQLite Database

## Database Tables
- reservations
- orders
- complaints
- restaurant_info
- chat_history

## Validation
The system validates reservation limits, booking dates,
minimum order amounts and complaint Order IDs.

The assistant is instructed not to invent restaurant
policies, menu items, prices or order information.

## Run Locally

Install dependencies:

pip install -r requirements.txt

Run backend:

uvicorn main:app --reload --port 8000

Run frontend:

cd frontend
npm install
npm run dev

Configure your GROQ_API_KEY securely before starting
the backend. Never upload API keys or database secrets
to GitHub.

## Testing
Backend API, frontend server, database tables and all
three AI tools were tested successfully.

Eight restaurant knowledge-base tests passed.

## Project
Saffron Courtyard – Intelligent Restaurant Assistant.
