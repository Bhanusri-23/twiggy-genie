# 🍽️ Twiggy Genie

## AI-Powered Food Ordering Platform

Twiggy Genie is an AI-powered food ordering platform that allows users to discover restaurants, explore menus, manage carts, place orders, and track deliveries using natural language through a Gemini-powered AI assistant.

The platform integrates Google Gemini AI with the Model Context Protocol (MCP) to provide intelligent food discovery and ordering experiences.

## Features

- Gemini AI Food Assistant
- Restaurant Search and Menu Discovery
- Add Items to Cart
- Cart Preview and Order Confirmation
- Order Placement and Tracking
- Order Cancellation
- User Authentication
- Dietary Preference and Allergen Restrictions
- MCP Server Integration
- AI-powered natural language conversations
- Simulated Delivery Tracking

## Technology Stack

- **Frontend:** React.js, Vite, JavaScript, CSS
- **Backend:** Python, FastAPI
- **Database:** SQLite, SQLAlchemy
- **AI:** Google Gemini API
- **Integration:** Model Context Protocol (MCP)
- **Authentication:** JWT
- **Testing:** Pytest, HTTPX, Custom Evaluation Script

## MCP Tools

The project provides eight MCP tools:

1. `search_restaurants`
2. `get_menu`
3. `add_to_cart`
4. `view_cart`
5. `preview_order`
6. `place_order`
7. `track_order`
8. `cancel_order`

These tools allow AI clients to interact with the food ordering platform through the MCP server.

## Project Structure

```text
twiggy-genie/
│
├── backend/
│   ├── app/
│   │   ├── models/
│   │   ├── routers/
│   │   ├── mcp_server/
│   │   ├── database.py
│   │   └── main.py
│   │
│   ├── agent.py
│   ├── eval.py
│   ├── eval_report.json
│   ├── eval_results.csv
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
│
├── dataset/
├── docs/
├── README.md
├── ARCHITECTURE.md
└── .gitignore
```

## Run Locally

### 1. Clone the Repository

```bash
git clone https://github.com/Bhanusri-23/twiggy-genie.git
cd twiggy-genie
```

### 2. Backend Setup

Open a terminal:

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file inside the `backend` folder:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Replace the placeholder with your own Gemini API key. Never commit API keys or secrets to GitHub.

### 4. Start the FastAPI Backend

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Backend URL:

http://127.0.0.1:8000

### 5. Start the MCP Server

Open another terminal:

```powershell
cd backend
.\venv\Scripts\Activate.ps1
python -m app.mcp_server.server
```

MCP endpoint:

http://127.0.0.1:8001/mcp

### 6. Start the Frontend

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Frontend URL:

http://localhost:5173

## API Documentation

After starting the backend, open:

http://127.0.0.1:8000/docs

Main API modules:

- Authentication
- Restaurants
- Dishes
- Cart
- Orders
- AI Chat

## Evaluation Results

The AI assistant was evaluated using a custom evaluation script containing 25 test intents.

### Evaluation Summary

| Metric | Result |
|---|---:|
| Total Test Intents | 25 |
| Matched Responses | 25 |
| Unmatched Responses | 0 |
| Keyword-Based Match Rate | 100% |
| Average Tool Calls | 1.44 |
| Average Latency | 11.45 seconds |
| Tool Errors | 0 |
| Estimated API Cost | Not Measured |

### Safety Validation

The following safety scenarios were tested:

- **Allergen Restriction:** Peanut Masala was rejected because it contains peanuts, which the evaluation user is allergic to.
- **Dietary Restriction:** Chicken Biryani was rejected because the evaluation user's dietary preference is vegetarian.

### Evaluation Notes

- Results are based on the current keyword-based evaluation script.
- The reported 100% represents the script's matched-response rate and is not an independent verification of every workflow or safety constraint.
- The current constraint-rejection metric does not reliably count AI-generated refusals.
- Token usage and estimated API cost are not currently measured.
- Delivery tracking uses simulated data rather than live GPS tracking.

Evaluation reports are saved in:

- `backend/eval_report.json`
- `backend/eval_results.csv`

## Project Status

Core restaurant search, menu discovery, cart management, order preview, order placement, tracking, cancellation, and MCP tool workflows have been tested locally.

The project currently supports AI-powered food ordering with dietary and allergen checks. Delivery tracking currently uses simulated data.

## Future Enhancements

- PostgreSQL database integration
- Real-time delivery tracking
- Automated order status updates
- Improved evaluation with database-level safety assertions
- LLM token usage and API cost measurement
- Streaming AI responses
- Stronger authentication for direct remote MCP access
- Cloud deployment

## Author

**Bhanu Sri**

GitHub: [Bhanusri-23](https://github.com/Bhanusri-23)

---

⭐ If you find this project interesting, consider giving the repository a star!