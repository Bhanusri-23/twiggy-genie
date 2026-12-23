
# 🍔 Twiggy Genie – AI-Powered Food Ordering Platform

Twiggy Genie is an AI-powered food ordering platform that allows users to discover restaurants, explore menus, manage carts, and place food orders through an intelligent AI assistant.

The platform integrates **Google Gemini AI, FastAPI, React, and Model Context Protocol (MCP)** to provide an interactive food-ordering experience.

## 🚀 Features

- AI-powered food ordering assistant using Google Gemini.
- Restaurant discovery and menu browsing.
- Add items to cart and preview orders.
- Secure user authentication using JWT.
- Food recommendations based on dietary preferences and allergies.
- AI-driven order placement using MCP tools.
- Order history and order tracking interface.
- Delivery partner assignment API.
- GPS tracking API endpoints (live coordinate integration under development).

## 🤖 MCP Tools

The AI assistant uses the following MCP tools:

1. `search_restaurants`
2. `get_menu`
3. `add_to_cart`
4. `view_cart`
5. `preview_order`
6. `place_order`
7. `track_order`
8. `cancel_order`

## 🛠️ Tech Stack

**Frontend**
- React.js
- Vite
- JavaScript
- CSS

**Backend**
- Python
- FastAPI
- SQLAlchemy
- SQLite
- JWT Authentication

**AI & Integration**
- Google Gemini AI
- Model Context Protocol (MCP)

**Testing**
- Pytest
- HTTPX
- Custom AI evaluation tests

## 📍 GPS Tracking APIs

| Method | Endpoint |
|---|---|
| PUT | `/gps/assign/{order_id}` |
| POST | `/gps/update/{order_id}` |
| GET | `/gps/location/{order_id}` |

The backend includes delivery partner assignment and GPS-related API endpoints. Persistent live-coordinate tracking and real-time map visualization are planned enhancements and are still under development.

## 📊 AI Evaluation

Local AI evaluation results:

- Test intents: 25
- Matched intents: 25
- Unmatched intents: 0
- Keyword match rate: 100%
- Average tool calls: 1.44
- Average latency: 11.45 seconds
- Tool errors: 0

*These are local evaluation results, not independent production benchmarks.*

## ⚙️ Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/Bhanusri-23/twiggy-genie.git
cd twiggy-genie
```

### 2. Backend setup

```bash
cd backend
python -m venv venv
```

Activate the environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure your environment variables in `.env`, including the required Gemini API key and application settings.

Start the FastAPI backend:

```bash
uvicorn app.main:app --reload --port 8000
```

API documentation:

`http://127.0.0.1:8000/docs`

### 3. Start the MCP server

Open another terminal:

```powershell
cd backend
.\venv\Scripts\Activate.ps1
python -m app.mcp_server.server
```

MCP endpoint:

`http://127.0.0.1:8001/mcp`

### 4. Frontend setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the frontend:

`http://localhost:5173`

## 🔮 Future Enhancements

- Complete live GPS coordinate integration.
- Real-time delivery location on an interactive map.
- Flutter-based Android and iOS applications.
- Real-time order status notifications.
- Additional AI-powered services and integrations.

## 👩‍💻 Developer

**K Bhanu Sri**

GitHub: [Bhanusri-23](https://github.com/Bhanusri-23)

Repository: [Twiggy Genie](https://github.com/Bhanusri-23/twiggy-genie)
