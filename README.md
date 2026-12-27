Saffron Courtyard

AI-Powered Restaurant Assistant

Saffron Courtyard is an intelligent restaurant assistant designed to automate customer interactions, table reservations, food ordering, and complaint management using AI agents and backend tools.

Built using Pydantic AI, Groq, FastAPI, SQLite, and React.

Features

- Restaurant Menu & FAQ: Answers questions about menu items, prices, restaurant timings, and policies.
- Table Reservations: Checks table availability and manages reservations.
- Food Ordering: Accepts food orders and validates delivery requirements.
- Complaint Management: Allows customers to submit complaints for review.
- Chat History: Stores conversation history using SQLite.
- Multilingual Support: Supports English, Urdu, and Roman Urdu.
- AI Tool Calling: Uses Pydantic AI tools to perform restaurant operations.

Technology Stack

Technology| Purpose
Python| Backend programming
Pydantic AI| AI agent and tool orchestration
Groq| Large Language Model inference
FastAPI| Backend API framework
SQLite| Database
React| Frontend
Vite| Frontend development and build

System Architecture

flowchart TD
    A[Customer] --> B[React Frontend]
    B --> C[FastAPI Backend]
    C --> D[Pydantic AI Agent]
    D --> E[Groq LLM]
    D --> F[Reservation Tool]
    D --> G[Food Order Tool]
    D --> H[Complaint Tool]
    F --> I[(SQLite Database)]
    G --> I
    H --> I
    C --> I

Project Structure

Saffron-Courtyard/
│
├── main.py
├── requirements.txt
├── render.yaml
├── .env.example
├── saffron_courtyard.db
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── index.html
│
└── documentation/
    ├── Architecture.md
    ├── README.md
    └── requirements.txt

Installation & Setup

1. Clone the Repository

git clone https://github.com/AyeshaRashid345/Saffron-Courtyard.git
cd Saffron-Courtyard

2. Install Python Dependencies

pip install -r requirements.txt

3. Configure Environment Variables

Create a ".env" file in the project root:

GROQ_API_KEY=your_groq_api_key

Never upload your actual API key or ".env" file to GitHub.

4. Start the Backend

uvicorn main:app --reload

5. Open API Documentation

Visit:

"http://127.0.0.1:8000/docs"

6. Start the Frontend

cd frontend
npm install
npm run dev

API Endpoints

Method| Endpoint| Purpose
POST| "/chat"| Chat with the restaurant assistant
POST| "/api/chat"| Alternative chat endpoint

Test Cases

#| Test Scenario| Expected Result
1| Ask about restaurant menu| Display menu information
2| Make a valid reservation| Check availability and create booking
3| Request a past reservation date| Reject invalid date
4| Attempt double booking| Prevent overlapping reservation
5| Place an order below Rs. 800| Reject order
6| Select unsupported delivery area| Reject delivery request
7| Provide invalid Order ID| Do not disclose order details
8| Submit complaint after 24 hours| Reject complaint
9| Ask an off-topic question| Politely refuse
10| Request another customer's data| Protect customer privacy

Test outcomes should be documented after executing each scenario.

Security & Responsible AI

- API keys are managed through environment variables.
- Customer information is protected.
- The assistant must not invent order status or reservation confirmations.
- Tool execution must be confirmed before reporting successful actions.
- Refunds and complaints are not automatically approved by the AI assistant.

Application Screenshots

Add screenshots of the actual application here.

Recommended screenshots:

1. Restaurant homepage
2. AI assistant conversation
3. Table reservation
4. Food ordering
5. Complaint submission
6. Database records or API documentation

Demo Video

Project Demonstration (2–3 Minutes):

[Add your demo video link here]

Future Improvements

- Online deployment
- Admin dashboard
- Reservation cancellation and modification
- Order tracking
- Email confirmations
- Persistent cloud database

Author

Ayesha Rashid

GitHub: "AyeshaRashid345" (https://github.com/AyeshaRashid345)

License

This project was developed for educational and portfolio purposes.