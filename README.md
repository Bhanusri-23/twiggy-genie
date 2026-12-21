\# Twiggy Genie



\## AI-Powered Food Ordering Platform



Twiggy Genie is an AI-powered food ordering platform that allows users to discover restaurants, explore menus, manage carts, place orders, and track deliveries using natural language through a Gemini-powered AI assistant.



\## Features



\- Gemini AI Food Assistant

\- Restaurant Search and Menu Discovery

\- Add Items to Cart

\- Cart Preview and Order Confirmation

\- Order Placement and Tracking

\- Order Cancellation

\- User Authentication

\- Dietary Preference and Allergen Restrictions

\- MCP Server Integration



\## Technology Stack



\- \*\*Frontend:\*\* React.js, Vite

\- \*\*Backend:\*\* Python, FastAPI

\- \*\*Database:\*\* SQLite, SQLAlchemy

\- \*\*AI:\*\* Google Gemini

\- \*\*Integration:\*\* Model Context Protocol (MCP)



\## MCP Tools



The project provides eight MCP tools:



1\. `search\_restaurants`

2\. `get\_menu`

3\. `add\_to\_cart`

4\. `view\_cart`

5\. `preview\_order`

6\. `place\_order`

7\. `track\_order`

8\. `cancel\_order`



\## Project Structure



```text

twiggy-genie/

├── backend/

│   ├── app/

│   │   ├── models/

│   │   ├── routers/

│   │   └── mcp\_server/

│   └── venv/

├── frontend/

├── dataset/

├── docs/

├── README.md

└── .gitignore

```



\## Run Locally



\### Backend



```bash

cd backend

python -m venv venv

```



Activate the virtual environment and install dependencies:



```bash

pip install -r requirements.txt

```



Start the API:



```bash

python -m uvicorn app.main:app --reload

```



\### Frontend



```bash

cd frontend

npm install

npm run dev

```



\## API Documentation



After starting the backend, open:



http://127.0.0.1:8000/docs



\## Project Status



Core restaurant search, menu, cart, order preview, placement, tracking, cancellation, and MCP tool workflows have been tested locally. Delivery tracking currently uses simulated data.



\## Author



\*\*Bhanu Sri\*\*



GitHub: https://github.com/Bhanusri-23

