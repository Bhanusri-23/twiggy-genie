
# 🍔 Twiggy Genie – AI-Powered Food Ordering Platform

Twiggy Genie is an AI-powered food ordering platform that helps users discover restaurants, explore menus, manage carts, and place food orders through an intelligent AI assistant.

The platform uses Google Gemini AI, FastAPI, React, and Model Context Protocol (MCP) to provide an interactive food ordering experience.

## 🚀 Key Features

- AI-powered food assistant using Google Gemini.
- Restaurant search and menu exploration.
- Add and remove food items from cart.
- Cart management and order preview.
- Place and cancel food orders.
- User authentication using JWT.
- Dietary preferences and allergen restrictions.
- MCP-based AI tool integration.
- Delivery partner assignment.
- Backend GPS tracking APIs for delivery locations.
- Order status and delivery tracking.

## 🧠 AI Assistant

The AI assistant understands food-related user requests and selects the appropriate backend tools through MCP.

Users can ask questions such as:

- Find restaurants in Chennai.
- Show me the menu.
- Add Paneer Butter Masala to my cart.
- Show my cart.
- Preview my order.
- Place my order.
- Track my order.
- Cancel my order.

## 🔧 MCP Integration

Twiggy Genie integrates Model Context Protocol (MCP) to connect the AI assistant with backend functionality.

### Available MCP Tools

1. `search_restaurants`
2. `get_menu`
3. `add_to_cart`
4. `view_cart`
5. `preview_order`
6. `place_order`
7. `track_order`
8. `cancel_order`

The MCP tools were tested successfully in the local development environment.

## 🛠️ Technology Stack

### Frontend
- React.js
- Vite
- JavaScript
- CSS

### Backend
- Python
- FastAPI
- SQLAlchemy
- SQLite
- JWT Authentication

### AI Integration
- Google Gemini API
- Model Context Protocol (MCP)

### Testing
- Pytest
- HTTPX
- Custom AI evaluation tests

## 📍 Delivery GPS Tracking

The backend includes GPS tracking APIs for delivery management.

Implemented endpoints:

- `PUT /gps/assign/{order_id}` – Assign a delivery partner.
- `POST /gps/update/{order_id}` – Update delivery partner coordinates.
- `GET /gps/location/{order_id}` – Retrieve delivery location.

These backend GPS APIs have been implemented and tested locally using demo coordinates.

Actual mobile device GPS integration and real-time customer map visualization are still under development.

## 📊 AI Evaluation Results

The AI assistant was evaluated using 25 test intents.

| Evaluation Metric | Result |
|---|---:|
| Total Test Intents | 25 |
| Matched Intents | 25 |
| Unmatched Intents | 0 |
| Keyword Match | 100% |
| Average Tool Calls | 1.44 |
| Average Latency | 11.45 seconds |
| Tool Errors | 0 |
| Cost Measurement | Not measured |

These results are from the local evaluation tests.

## ⚙️ Local Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Bhanusri-23/twiggy-genie.git
cd twiggy-genie
```

### 2. Backend Setup

```bash
cd backend
python -m venv venv
```

Activate virtual environment:

**Windows PowerShell**
```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure the required environment variables in a `.env` file.

Example:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Start the backend:

```bash
python -m uvicorn app.main:app --reload
```

Backend URL:

`http://127.0.0.1:8000`

Swagger API documentation:

`http://127.0.0.1:8000/docs`

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend URL:

`http://localhost:5173`

### 4. MCP Server

Open another terminal:

```bash
cd backend
python -m app.mcp_server.server
```

MCP server URL:

`http://127.0.0.1:8001/mcp`

## 📌 Project Status

The project supports AI-powered food ordering, restaurant and menu discovery, cart management, order placement, authentication, and dietary and allergen checks.

The MCP tools and backend GPS tracking APIs have been tested locally.

Flutter-based actual device GPS integration, real-time customer map visualization, and cloud deployment are planned as further development.

## 🔮 Future Enhancements

- Flutter-based delivery partner mobile application.
- Actual device GPS integration.
- Real-time customer delivery map visualization.
- Cloud deployment.
- Improved real-time order updates.
- AI response streaming.
- Enhanced remote MCP authentication.
- Integration with additional restaurant and delivery services.

## 👩‍💻 Developer

**K Bhanu Sri**

GitHub: [Bhanusri-23](https://github.com/Bhanusri-23)

Project Repository: [Twiggy Genie](https://github.com/Bhanusri-23/twiggy-genie)

---

⭐ If you find this project interesting, feel free to explore the repository!
