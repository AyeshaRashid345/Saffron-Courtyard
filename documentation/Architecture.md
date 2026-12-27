# System Architecture

```mermaid
flowchart TD
    A[Customer] --> B[React + Vite Frontend]
    B --> C[FastAPI Backend]
    C --> D[Pydantic AI Agent]
    D --> E[Groq LLM]
    D --> F[Reservation Tool]
    D --> G[Food Order Tool]
    D --> H[Complaint Tool]
    F --> I[(SQLite Database)]
    G --> I
    H --> I
    C --> J[(Chat History)]
```

## Components

- Frontend: React and Vite
- API Layer: FastAPI
- Agent Framework: Pydantic AI
- Language Model: Groq
- Database: SQLite
- Tools: Reservations, food orders and complaints
