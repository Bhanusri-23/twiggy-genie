\# Twiggy Genie – System Architecture



\## 1. Overview



Twiggy Genie is an AI-powered food ordering platform that combines a React frontend, FastAPI backend, Google Gemini AI, and Model Context Protocol (MCP) server.



Users can interact with the AI assistant using natural language to discover restaurants, explore menus, manage carts, place orders, and track order status.



\## 2. High-Level Architecture



```text

&#x20;            USER

&#x20;              |

&#x20;              v

&#x20;      REACT FRONTEND

&#x20;         (Vite)

&#x20;              |

&#x20;              v

&#x20;       FASTAPI BACKEND

&#x20;              |

&#x20;      +-------+--------+

&#x20;      |                |

&#x20;      v                v

&#x20; GEMINI AI AGENT    REST API

&#x20;      |                |

&#x20;      v                v

&#x20;   MCP CLIENT      SQLALCHEMY

&#x20;      |                |

&#x20;      v                v

&#x20;   MCP SERVER      SQLITE DATABASE

&#x20;      |

&#x20;      v

&#x20;  EIGHT MCP TOOLS

```



\## 3. Technology Stack



| Layer | Technology |

|---|---|

| Frontend | React.js, Vite |

| Backend | Python, FastAPI |

| AI Model | Google Gemini |

| AI Integration | MCP Client |

| MCP Server | Python MCP SDK |

| Database | SQLite |

| ORM | SQLAlchemy |

| API Testing | Swagger UI |



\## 4. Frontend Architecture



The React frontend provides:



\- User login interface

\- AI food assistant chat interface

\- Restaurant and menu discovery

\- Cart interaction

\- Order preview and confirmation

\- Order tracking and cancellation



The frontend communicates with the FastAPI backend through HTTP requests.



\## 5. Backend Architecture



The FastAPI backend handles:



\- User authentication

\- Restaurant management

\- Dish and menu management

\- Cart management

\- Order management

\- AI chat integration

\- Database operations



SQLAlchemy is used to interact with the SQLite database.



\## 6. Gemini AI Agent



Google Gemini powers the Twiggy Genie conversational assistant.



The AI agent:



1\. Understands natural-language food requests.

2\. Identifies user preferences and restrictions.

3\. Selects appropriate MCP tools.

4\. Retrieves restaurant and menu information.

5\. Manages cart operations.

6\. Previews orders before confirmation.

7\. Requests explicit confirmation before placing orders.



\## 7. MCP Server Architecture



The MCP server exposes eight tools:



| Tool | Responsibility |

|---|---|

| search\_restaurants | Search available restaurants |

| get\_menu | Retrieve restaurant menus |

| add\_to\_cart | Add dishes to cart |

| view\_cart | View cart contents |

| preview\_order | Preview order details |

| place\_order | Place confirmed orders |

| track\_order | Retrieve order status |

| cancel\_order | Cancel eligible orders |



The MCP server uses Streamable HTTP transport and is configured at `/mcp`.



\## 8. Order Workflow



```text

User Request

&#x20;    |

&#x20;    v

AI Understands Request

&#x20;    |

&#x20;    v

Search Restaurants

&#x20;    |

&#x20;    v

Explore Menu

&#x20;    |

&#x20;    v

Add Items to Cart

&#x20;    |

&#x20;    v

Preview Order

&#x20;    |

&#x20;    v

User Confirmation

&#x20;    |

&#x20;    v

Place Order

&#x20;    |

&#x20;    v

Track / Cancel Order

```



\## 9. Database Design



Main database entities:



\- User

\- Restaurant

\- Dish

\- Cart

\- CartItem

\- Order

\- OrderConfirmation



These entities support user-specific food ordering and order management.



\## 10. Safety and Validation



The application includes validation for:



\- User authentication

\- Dietary restrictions

\- Allergen restrictions

\- Dish availability

\- Restaurant availability

\- Order confirmation

\- Additional confirmation for orders above ₹2,000



\## 11. Delivery Tracking



The current prototype uses simulated delivery status updates and demonstration delivery-partner details. It does not provide live GPS tracking.



\## 12. Future Improvements



\- PostgreSQL deployment

\- Secure bearer authentication for direct MCP clients

\- Real-time streaming responses

\- Persistent chat history

\- Automated delivery status simulation

\- Live delivery partner integration

\- Cloud deployment



\## 13. Author



\*\*Bhanu Sri\*\*



GitHub: https://github.com/Bhanusri-23

