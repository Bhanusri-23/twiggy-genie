
import { useState } from "react";
import "./App.css";

const API_BASE = "http://127.0.0.1:8000";

function App() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [token, setToken] = useState("");
  const [loginLoading, setLoginLoading] = useState(false);

  const [message, setMessage] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  // LOGIN
  async function handleLogin(e) {
    e.preventDefault();
    setLoginLoading(true);

    try {
      const formData = new URLSearchParams();
      formData.append("username", email);
      formData.append("password", password);

      const response = await fetch(`${API_BASE}/auth/login`, {
        method: "POST",
        headers: {
          "Content-Type": "application/x-www-form-urlencoded",
        },
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Login failed");
      }

      setToken(data.access_token);
      setEmail("");
      setPassword("");

      alert("Login successful! Welcome to Twiggy Genie.");
    } catch (error) {
      alert(error.message);
    } finally {
      setLoginLoading(false);
    }
  }

  // SEND CHAT MESSAGE
  async function sendMessage(text = message) {
    if (!text.trim() || loading) return;

    const userMessage = text.trim();

    setMessages((prev) => [
      ...prev,
      { sender: "user", text: userMessage },
    ]);

    setMessage("");
    setLoading(true);

    try {
      const response = await fetch(`${API_BASE}/ai/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          message: userMessage,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Backend request failed");
      }

      setMessages((prev) => [
        ...prev,
        {
          sender: "bot",
          text: data.reply || "No response received.",
        },
      ]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          sender: "bot",
          text: `Sorry! Something went wrong: ${error.message}`,
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  function newChat() {
    setMessages([]);
    setMessage("");
  }

  // LOGIN SCREEN
  if (!token) {
    return (
      <div className="app-container">
        <div style={{
          margin: "auto",
          width: "min(400px, 90%)",
          padding: "30px",
          background: "white",
          borderRadius: "16px",
          color: "#222"
        }}>
          <h1>🍽️ Twiggy Genie</h1>
          <h2>Login</h2>
          <p>Login to start ordering with your AI assistant.</p>

          <form onSubmit={handleLogin}>
            <input
              type="email"
              placeholder="Email address"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              style={{ width: "100%", padding: "12px", marginBottom: "12px" }}
            />

            <input
              type="password"
              placeholder="Password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              style={{ width: "100%", padding: "12px", marginBottom: "16px" }}
            />

            <button
              type="submit"
              disabled={loginLoading}
              style={{ width: "100%", padding: "12px" }}
            >
              {loginLoading ? "Logging in..." : "Login"}
            </button>
          </form>
        </div>
      </div>
    );
  }

  // MAIN APPLICATION
  return (
    <div className="app-container">

      <aside className="sidebar">
        <div className="brand">
          <span className="brand-icon">🍽️</span>
          <h2>Twiggy Genie</h2>
        </div>

        <button className="new-chat" onClick={newChat}>
          + New Chat
        </button>

        <p className="sidebar-heading">MENU</p>
        <div className="side-link active">💬 AI Assistant</div>
        <div className="side-link">🍴 Restaurants</div>
        <div className="side-link">📦 My Orders</div>
        <div className="side-link">🛒 My Cart</div>

        <div className="profile">
          <div className="avatar">B</div>
          <div>
            <strong>Bhanu</strong>
            <small>Food Lover</small>
          </div>
        </div>
      </aside>

      <main className="main-content">

        <header className="topbar">
          <div>
            <h3>AI Food Assistant</h3>
            <span className="online">● Online</span>
          </div>
          <div className="topbar-right">📍 Chennai</div>
        </header>

        <section className="chat-area">

          {messages.length === 0 ? (
            <div className="welcome">
              <div className="welcome-icon">👨‍🍳</div>

              <h1>Hey Bhanu! What are you craving today?</h1>

              <p>
                I'm Twiggy Genie, your personal AI food
                ordering assistant. Tell me what you would love to eat!
              </p>

              <div className="suggestions">
                <button onClick={() => sendMessage("Find restaurants in Chennai")}>
                  🍴 Find restaurants
                </button>

                <button onClick={() => sendMessage("Show vegetarian food")}>
                  🥗 Vegetarian food
                </button>

                <button onClick={() => sendMessage("Show my cart")}>
                  🛒 View my cart
                </button>

                <button onClick={() => sendMessage("Track my order")}>
                  📦 Track my order
                </button>
              </div>
            </div>
          ) : (
            <div className="messages">
              {messages.map((item, index) => (
                <div
                  key={index}
                  className={`message ${item.sender}`}
                >
                  <span>{item.sender === "bot" ? "🤖 " : "👤 "}</span>
                  <span>{item.text}</span>
                </div>
              ))}

              {loading && (
                <div className="message bot">
                  🤖 Twiggy Genie is thinking...
                </div>
              )}
            </div>
          )}

        </section>

        <div className="chat-input-area">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              sendMessage();
            }}
          >
            <input
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              placeholder="Ask me anything about food..."
              disabled={loading}
            />

            <button type="submit" disabled={loading || !message.trim()}>
              {loading ? "..." : "➤"}
            </button>
          </form>

          <small>Powered by Twiggy Genie AI</small>
        </div>

      </main>

      <aside className="cart-panel">
        <h2>🛒 Your Cart</h2>

        <p className="cart-subtitle">
          Ask Twiggy Genie to view or update your cart.
        </p>

        <div className="cart-item">
          <div className="food-icon">🍛</div>
          <div className="food-details">
            <strong>Live cart available</strong>
            <small>Connected to AI backend</small>
          </div>
        </div>

        <button
          className="checkout-button"
          onClick={() => sendMessage("Show my cart")}
          disabled={loading}
        >
          View Live Cart →
        </button>

        <div className="secure-note">
          🔒 Secure food ordering
        </div>
      </aside>

    </div>
  );
}

export default App;
