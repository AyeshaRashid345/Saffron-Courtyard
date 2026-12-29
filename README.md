🍽️ Saffron Courtyard

AI-Powered Restaurant Assistant

Saffron Courtyard is an AI-powered restaurant assistant developed to automate restaurant interactions and improve customer experience. It helps customers explore the restaurant menu, ask questions, make or modify reservations, place or manage food orders, check order status, and submit complaints.

The project uses Pydantic AI, Groq, FastAPI, SQLite, React, and Vite to provide an interactive multilingual restaurant assistant.

---

🌐 Live Demo

Live Application: https://saffron-courtyard.vercel.app/

GitHub Repository: https://github.com/AyeshaRashid345/Saffron-Courtyard

---

✨ Features

1. AI Restaurant Assistant

- Answers restaurant-related questions.
- Provides menu information and prices.
- Explains restaurant timings and policies.
- Uses Groq-powered AI through Pydantic AI.

2. Multilingual Support

- English language support.
- Urdu language support.
- Roman Urdu language support.

3. Table Reservation Management

- Create new reservations.
- Check table availability.
- Modify existing reservations.
- Cancel reservations.
- Validate reservation dates and times.
- Prevent overlapping bookings.

4. Food Order Management

- Place food orders.
- Calculate order totals.
- Validate minimum order requirements.
- Apply delivery charges according to delivery area.
- Modify existing orders.
- Cancel existing orders.
- Check order status using Order ID and phone number.

5. Complaint Management

- Submit customer complaints.
- Validate Order IDs.
- Apply the 24-hour complaint submission policy.
- Store complaint records in SQLite.

6. Database Management

- Store reservation records.
- Store food orders.
- Store customer complaints.
- Maintain chat history.
- Use SQLite for data management.

7. Deployment

- Frontend and backend project deployment.
- Live application hosted on Vercel.

---

🛠️ Technology Stack

Technology| Purpose
Python| Backend programming
Pydantic AI| AI agent and tool orchestration
Groq| Large Language Model inference
FastAPI| Backend API development
SQLite| Database management
React| Frontend development
Vite| Frontend development server and build tool
JavaScript| Frontend functionality
GitHub| Version control and source code hosting
Vercel| Application deployment

---

🏗️ System Architecture

The application follows this architecture:

              Customer
                  |
                  v
            React Frontend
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
          Agent Tool Calling
                  |
       +----------+----------+
       |          |          |
       v          v          v
  Reservation   Food Order  Complaint
      Tool        Tool       Tool
       |          |          |
       +----------+----------+
                  |
                  v
             SQLite Database

---

📁 Project Structure

Saffron-Courtyard/
│
├── main.py
├── requirements.txt
├── render.yaml
├── vercel.json
├── .env.example
├── saffron_courtyard.db
│
├── backend/
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── Main.jsx
│   │   ├── App.css
│   │   └── index.css
│   ├── public/
│   ├── package.json
│   └── index.html
│
├── documentation/
│   └── Architecture.md
│
└── README.md

---

🍛 Restaurant Information

Restaurant: Saffron Courtyard
Location: Block 4, Clifton, Karachi, Pakistan
Currency: Pakistani Rupees (PKR)

Opening Hours:

- Saturday – Thursday: 12 PM – 11 PM
- Friday: 2 PM – 11 PM

Reservation Policy:

- Maximum 10 guests per reservation.
- Reservations can be made up to 30 days in advance.
- Last reservation time is 9:30 PM.
- Reservation availability is checked before confirmation.

Delivery Information:

- Clifton: Rs. 100
- DHA: Rs. 150
- Saddar: Rs. 200
- PECHS: Rs. 250
- Minimum food order: Rs. 800

---

🔌 API Endpoints

Method| Endpoint| Description
POST| "/chat"| Interact with the AI restaurant assistant
POST| "/api/chat"| Chat API endpoint used by the frontend

FastAPI interactive documentation:

http://127.0.0.1:8000/docs

---

⚙️ Installation and Setup

1. Clone the Repository

git clone https://github.com/AyeshaRashid345/Saffron-Courtyard.git
cd Saffron-Courtyard

2. Install Python Dependencies

pip install -r requirements.txt

3. Configure Environment Variables

Create a ".env" file in the project root:

GROQ_API_KEY=your_groq_api_key

Never upload your actual API key or ".env" file to GitHub.

4. Run the Backend

uvicorn main:app --reload

Backend address:

http://127.0.0.1:8000

5. Run the Frontend

Open another terminal:

cd frontend
npm install
npm run dev

Open the local frontend URL provided by Vite.

---

🧪 Project Testing

The following test scenarios are used to evaluate the assistant.

No.| Test Scenario| Expected Result
1| Ask about restaurant menu and prices| Display correct menu information
2| Make a valid reservation| Check availability and save reservation
3| Modify an existing reservation| Update reservation time
4| Cancel an existing reservation| Update reservation status
5| Place a valid food order| Save order and calculate total
6| Modify or cancel an existing order| Update order information or status
7| Check food order status| Display matching order information
8| Submit a valid complaint| Save complaint in database
9| Request Urdu or Roman Urdu conversation| Respond in the customer's language
10| Attempt an invalid reservation or order| Reject invalid request

Test results should be recorded after executing the scenarios against the deployed application.

---

🔐 Security and Responsible AI

- API keys are managed through environment variables.
- Customer information is handled through database validation.
- The assistant must not invent order statuses.
- Reservations and orders are confirmed only after successful tool execution.
- Invalid Order IDs are rejected.
- The assistant follows restaurant policies and validation rules.

---

📸 Application Screenshots

Screenshots of the deployed application will be added here.

1. Restaurant AI Assistant Homepage
2. Menu Information
3. New Table Reservation
4. Reservation Modification
5. Food Order Placement
6. Order Status Checking
7. Complaint Submission
8. Urdu / Roman Urdu Conversation

---

🎥 Project Demonstration Video

Saffron Courtyard – AI Restaurant Assistant

A short demonstration video showing the main features and workflow of the application.

[Add Project Demonstration Video Link Here]

---

🚀 Future Improvements

The following features can be added in future versions:

- Email confirmation integration.
- SMS notifications.
- Dedicated restaurant admin dashboard.
- Online payment integration.
- Persistent cloud database.
- Enhanced customer order tracking.
- Full restaurant e-commerce website with cart and checkout.

---

👩‍💻 Developed By

Ayesha Rashid

GitHub: https://github.com/AyeshaRashid345

Project: Saffron Courtyard – AI-Powered Restaurant Assistant

Purpose: Educational Project and Portfolio Development.

---

📄 License

This project was developed for educational and portfolio purposes.
