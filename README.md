🍽️ Saffron Courtyard

AI-Powered Restaurant Assistant

Saffron Courtyard is an intelligent restaurant assistant designed to improve customer experience by automating restaurant interactions, table reservations, food ordering, and complaint management.

The project uses Pydantic AI, Groq, FastAPI, SQLite, and React to provide an interactive AI-powered restaurant experience.

🌐 ## Live Demo

[Open Saffron Courtyard](https://pittsburgh-anderson-bathrooms-gorgeous.trycloudflare.com/)

*Demo hosted using Cloudflare Tunnel.*

✨ Features

- Restaurant Menu & FAQ: Answers questions about menu items, prices, timings, and restaurant policies.
- Table Reservations: Checks table availability and handles reservations.
- Food Ordering: Accepts food orders and validates delivery requirements.
- Complaint Management: Allows customers to submit complaints.
- Chat History: Stores conversation history using SQLite.
- Multilingual Support: Supports English, Urdu, and Roman Urdu.
- AI Tool Calling: Uses Pydantic AI tools to perform restaurant operations.

🛠️ Technology Stack

Technology| Purpose
Python| Backend programming
Pydantic AI| AI agent and tool orchestration
Groq| LLM inference
FastAPI| Backend API framework
SQLite| Database management
React| Frontend development
Vite| Frontend tooling

🏗️ System Architecture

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

📁 Project Structure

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

⚙️ Installation & Setup

1. Clone Repository

git clone https://github.com/AyeshaRashid345/Saffron-Courtyard.git
cd Saffron-Courtyard

2. Install Python Dependencies

pip install -r requirements.txt

3. Configure Environment Variables

Create a ".env" file in the project root:

GROQ_API_KEY=your_groq_api_key

Never upload your actual API key or ".env" file to GitHub.

4. Run Backend

uvicorn main:app --reload

5. Access API Documentation

Open:

"http://127.0.0.1:8000/docs"

6. Run Frontend

cd frontend
npm install
npm run dev

🔌 API Endpoints

Method| Endpoint| Purpose
POST| "/chat"| Chat with the restaurant assistant
POST| "/api/chat"| Alternative chat endpoint

Refer to the FastAPI documentation for available request schemas.

🧪 Test Cases

#| Test Scenario| Expected Result
1| Ask about restaurant menu| Display menu information
2| Make a valid reservation| Check availability and create booking
3| Request a past reservation date| Reject invalid date
4| Attempt double booking| Prevent overlapping reservation
5| Place an order below Rs. 800| Reject order
6| Select unsupported delivery area| Reject delivery
7| Provide invalid Order ID| Do not disclose order details
8| Submit complaint after 24 hours| Reject complaint
9| Ask an off-topic question| Politely refuse
10| Request another customer's data| Protect customer privacy

Test outcomes should be recorded after executing each scenario.

🔐 Security & Responsible AI

- API keys are stored using environment variables.
- Customer information must remain private.
- The assistant must not invent order statuses or reservation confirmations.
- Tools must confirm successful actions before the assistant reports completion.
- The AI assistant does not independently approve refunds or promise discounts.

📸 Application Screenshots

Screenshots of the actual application:

1. Restaurant Homepage
2. AI Assistant Conversation
3. Table Reservation
4. Food Ordering
5. Complaint Submission
6. API Documentation

🎥 Project Demonstration Video

Saffron Courtyard — AI Restaurant Assistant (2–3 Minutes)

"Watch Project Demo" (ADD_YOUR_VIDEO_LINK_HERE)

🚀 Future Improvements

- Permanent cloud deployment
- Admin dashboard
- Reservation cancellation and modification
- Order tracking
- Email confirmations
- Persistent cloud database

👩‍💻 Author

Ayesha Rashid

GitHub: "AyeshaRashid345" (https://github.com/AyeshaRashid345)

📄 License

Developed for educational and portfolio purposes.