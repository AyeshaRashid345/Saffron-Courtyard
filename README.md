# Saffron Courtyard

AI Restaurant Assistant using Pydantic AI, Groq, FastAPI, SQLite and React.

## Features
- Restaurant menu and FAQ assistant
- Table reservations
- Food ordering
- Complaint submission
- SQLite chat history
- Urdu and Roman Urdu support

## Architecture
React Frontend -> FastAPI -> Pydantic AI Agent -> Groq
Agent Tools -> SQLite Database

## Setup
1. Install requirements: pip install -r requirements.txt
2. Set GROQ_API_KEY as an environment variable.
3. Run: uvicorn main:app --reload
4. API documentation: http://127.0.0.1:8000/docs

## API
POST /chat
POST /api/chat

## Test Cases
| Test | Expected |
|---|---|
| Menu question | Show menu |
| Valid reservation | Check availability |
| Past reservation date | Reject |
| Double booking | Reject |
| Order below Rs.800 | Reject |
| Unsupported delivery area | Reject |
| Invalid Order ID | Reject |
| Complaint after 24 hours | Reject |
| Off-topic question | Politely refuse |
| Another customer's data | Protect privacy |

## Security
Never upload API keys or .env files to GitHub.
Set GROQ_API_KEY in hosting environment variables.

## Screenshots and Demo
Add actual screenshots and 2-3 minute demo video before submission.
