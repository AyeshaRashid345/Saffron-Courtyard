
import { useState, useRef, useEffect } from "react";

export default function App() {
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      text: "Welcome to Saffron Courtyard! 🌿 I'm your restaurant assistant. Ask me about our menu, make a reservation, place a food order, or submit a complaint."
    }
  ]);

  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const [messageHistory, setMessageHistory] = useState(null);

  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: "smooth"
    });
  }, [messages, loading]);

  async function sendMessage(text = input) {
    const message = text.trim();

    if (!message || loading) return;

    setMessages(prev => [
      ...prev,
      {
        role: "user",
        text: message
      }
    ]);

    setInput("");
    setLoading(true);

    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({
          message: message,
          session_id: sessionId,
          message_history: messageHistory
        })
      });

      if (!response.ok) {
        throw new Error(
          `Server error: ${response.status}`
        );
      }

      const data = await response.json();

      if (data.session_id) {
        setSessionId(data.session_id);
      }

      if (data.message_history) {
        setMessageHistory(data.message_history);
      }

      setMessages(prev => [
        ...prev,
        {
          role: "assistant",
          text: data.response ||
            "Sorry, I couldn't generate a response."
        }
      ]);

    } catch (error) {
      setMessages(prev => [
        ...prev,
        {
          role: "assistant",
          text:
            "Unable to connect to the server. Please try again. (" +
            error.message +
            ")"
        }
      ]);

    } finally {
      setLoading(false);
    }
  }

  const quickPrompts = [
    "Show me the menu",
    "What are your opening hours?",
    "I want to book a table",
    "I want to place an order"
  ];

  return (
    <div className="app">

      <style>{`
        * {
          box-sizing: border-box;
        }

        body {
          margin: 0;
          background: #f7f3eb;
        }

        #root {
          width: 100%;
          max-width: 100%;
          min-height: 100vh;
          margin: 0;
          border: 0;
          text-align: left;
          display: block;
        }

        .app {
          min-height: 100vh;
          background: #f7f3eb;
          color: #29251f;
          font-family: Arial, sans-serif;
        }

        .topbar {
          background: #183b2c;
          color: white;
          padding: 20px 7%;
          display: flex;
          align-items: center;
          justify-content: space-between;
        }

        .brand {
          font-size: 23px;
          font-weight: bold;
          letter-spacing: 1px;
        }

        .tagline {
          color: #e4c98c;
          font-size: 12px;
          margin-top: 5px;
        }

        .status {
          color: #d9e8d7;
          font-size: 13px;
        }

        .hero {
          text-align: center;
          padding: 42px 15px 25px;
        }

        .hero h1 {
          color: #183b2c;
          font-size: clamp(30px, 5vw, 43px);
          margin: 0 0 10px;
          font-family: Georgia, serif;
        }

        .hero p {
          color: #756b5c;
          font-size: 15px;
        }

        .chat {
          max-width: 850px;
          margin: 0 auto 35px;
          padding: 0 16px;
        }

        .chatbox {
          background: white;
          border: 1px solid #e8dfd0;
          border-radius: 18px;
          overflow: hidden;
          box-shadow: 0 8px 30px #382b1510;
        }

        .chathead {
          padding: 17px 20px;
          background: #eee8dc;
          border-bottom: 1px solid #e4dac9;
          font-weight: bold;
          color: #294331;
        }

        .messages {
          height: 390px;
          overflow-y: auto;
          padding: 20px;
          display: flex;
          flex-direction: column;
          gap: 15px;
        }

        .bubble {
          max-width: 85%;
          padding: 13px 16px;
          border-radius: 15px;
          white-space: pre-wrap;
          overflow-wrap: anywhere;
          line-height: 1.55;
          font-size: 14px;
        }

        .assistant {
          align-self: flex-start;
          background: #f1eee7;
        }

        .user {
          align-self: flex-end;
          background: #214a35;
          color: white;
        }

        .typing {
          color: #8b806e;
          font-size: 13px;
        }

        .quick {
          display: flex;
          flex-wrap: wrap;
          gap: 8px;
          padding: 0 18px 15px;
        }

        .quick button {
          background: #fff;
          border: 1px solid #d8cbb5;
          color: #36533d;
          padding: 9px 12px;
          border-radius: 20px;
          cursor: pointer;
          font-size: 12px;
        }

        .quick button:hover {
          background: #e9efdf;
        }

        .inputrow {
          display: flex;
          gap: 10px;
          padding: 15px 18px;
          border-top: 1px solid #eee7dc;
        }

        .inputrow input {
          flex: 1;
          min-width: 0;
          padding: 14px;
          border: 1px solid #d9d0c2;
          border-radius: 10px;
          font-size: 14px;
          outline: none;
        }

        .inputrow input:focus {
          border-color: #315c40;
        }

        .send {
          border: 0;
          border-radius: 10px;
          padding: 0 23px;
          background: #bd9650;
          color: #fff;
          font-weight: bold;
          cursor: pointer;
        }

        .send:disabled {
          opacity: .5;
          cursor: not-allowed;
        }

        .footer {
          text-align: center;
          color: #817666;
          padding: 10px 15px 25px;
          font-size: 12px;
          line-height: 1.8;
        }

        @media(max-width: 550px) {
          .topbar {
            padding: 17px 5%;
          }

          .status {
            font-size: 11px;
          }

          .messages {
            height: 380px;
            padding: 14px;
          }

          .bubble {
            max-width: 93%;
          }

          .inputrow {
            padding: 12px;
          }

          .send {
            padding: 0 16px;
          }
        }
      `}</style>

      <header className="topbar">
        <div>
          <div className="brand">
            🌿 SAFFRON COURTYARD
          </div>

          <div className="tagline">
            A Taste of Tradition
          </div>
        </div>

        <div className="status">
          ● AI Assistant Online
        </div>
      </header>

      <section className="hero">
        <h1>Welcome to Saffron Courtyard</h1>

        <p>
          Your personal dining assistant.
          How may we serve you today?
        </p>
      </section>

      <main className="chat">
        <div className="chatbox">

          <div className="chathead">
            💬 Restaurant AI Assistant
          </div>

          <div className="messages">
            {messages.map((msg, index) => (
              <div
                key={index}
                className={`bubble ${msg.role}`}
              >
                {msg.text}
              </div>
            ))}

            {loading && (
              <div className="typing">
                Assistant is typing...
              </div>
            )}

            <div ref={bottomRef} />
          </div>

          <div className="quick">
            {quickPrompts.map(prompt => (
              <button
                key={prompt}
                onClick={() => sendMessage(prompt)}
                disabled={loading}
              >
                {prompt}
              </button>
            ))}
          </div>

          <form
            className="inputrow"
            onSubmit={e => {
              e.preventDefault();
              sendMessage();
            }}
          >
            <input
              value={input}
              onChange={e => setInput(e.target.value)}
              placeholder="Ask anything about our restaurant..."
              disabled={loading}
            />

            <button
              className="send"
              disabled={loading || !input.trim()}
            >
              {loading ? "..." : "Send ➤"}
            </button>
          </form>

        </div>
      </main>

      <footer className="footer">
        Saffron Courtyard · Block 4, Clifton, Karachi

        <br />

        Saturday–Thursday: 12 PM–11 PM |
        Friday: 2 PM–11 PM

        <br />

        Powered by Pydantic AI & Groq
      </footer>

    </div>
  );
}
