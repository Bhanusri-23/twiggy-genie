
import React, { useEffect, useState } from "react";
import "./App.css";

const API = "https://twiggy-genie-api-4ppz.onrender.com";

// Local dish photos: one separate image file for every supported dish.
const FOOD_IMAGES = {
  'idly': `/images/dishes/idly.webp`,
  'masala-dosa': `/images/dishes/masala-dosa.webp`,
  'plain-dosa': `/images/dishes/plain-dosa.webp`,
  'pongal': `/images/dishes/pongal.webp`,
  'poori-masala': `/images/dishes/poori-masala.webp`,
  'veg-meals': `/images/dishes/veg-meals.webp`,
  'south-indian-thali': `/images/dishes/south-indian-thali.webp`,
  'paneer-butter-masala': `/images/dishes/paneer-butter-masala.webp`,
  'veg-fried-rice': `/images/dishes/veg-fried-rice.webp`,
  'veg-noodles': `/images/dishes/veg-noodles.webp`,
  'gobi-manchurian': `/images/dishes/gobi-manchurian.webp`,
  'mushroom-pepper-fry': `/images/dishes/mushroom-pepper-fry.webp`,
  'chilli-paneer': `/images/dishes/chilli-paneer.webp`,
  'dal-tadka': `/images/dishes/dal-tadka.webp`,
  'jeera-rice': `/images/dishes/jeera-rice.webp`,
  'chicken-biryani': `/images/dishes/chicken-biryani.webp`,
  'mutton-biryani': `/images/dishes/mutton-biryani.webp`,
  'chicken-fried-rice': `/images/dishes/chicken-fried-rice.webp`,
  'chicken-65': `/images/dishes/chicken-65.webp`,
  'egg-fried-rice': `/images/dishes/egg-fried-rice.webp`,
  'fish-curry': `/images/dishes/fish-curry.webp`,
  'prawn-masala': `/images/dishes/prawn-masala.webp`,
  'french-fries': `/images/dishes/french-fries.webp`,
  'veg-burger': `/images/dishes/veg-burger.webp`,
  'gulab-jamun': `/images/dishes/gulab-jamun.webp`
};

const FOOD_ALIASES = {
  'idly': 'idly',
  'idli': 'idly',
  'idlys': 'idly',
  'idlis': 'idly',
  'masala dosa': 'masala-dosa',
  'masala dosai': 'masala-dosa',
  'masala dosha': 'masala-dosa',
  'plain dosa': 'plain-dosa',
  'plain dosai': 'plain-dosa',
  'plain dosha': 'plain-dosa',
  'pongal': 'pongal',
  'ven pongal': 'pongal',
  'khara pongal': 'pongal',
  'poori': 'poori-masala',
  'puri': 'poori-masala',
  'poori masala': 'poori-masala',
  'puri masala': 'poori-masala',
  'potato masala': 'poori-masala',
  'veg meals': 'veg-meals',
  'veg meal': 'veg-meals',
  'vegetarian meals': 'veg-meals',
  'south indian thali': 'south-indian-thali',
  'south indian meals': 'south-indian-thali',
  'south indian meal': 'south-indian-thali',
  'paneer butter masala': 'paneer-butter-masala',
  'paneer butter': 'paneer-butter-masala',
  'veg fried rice': 'veg-fried-rice',
  'vegetable fried rice': 'veg-fried-rice',
  'veg friedrice': 'veg-fried-rice',
  'veg noodles': 'veg-noodles',
  'vegetable noodles': 'veg-noodles',
  'hakka noodles': 'veg-noodles',
  'gobi manchurian': 'gobi-manchurian',
  'gobhi manchurian': 'gobi-manchurian',
  'gobi manchuria': 'gobi-manchurian',
  'cauliflower manchurian': 'gobi-manchurian',
  'mushroom pepper fry': 'mushroom-pepper-fry',
  'mashroom pepper fry': 'mushroom-pepper-fry',
  'mushroom pepper': 'mushroom-pepper-fry',
  'chilli paneer': 'chilli-paneer',
  'chili paneer': 'chilli-paneer',
  'chilli panner': 'chilli-paneer',
  'dal tadka': 'dal-tadka',
  'daal tadka': 'dal-tadka',
  'jeera rice': 'jeera-rice',
  'jira rice': 'jeera-rice',
  'chicken biryani': 'chicken-biryani',
  'chicken biriyani': 'chicken-biryani',
  'mutton biryani': 'mutton-biryani',
  'mutton biriyani': 'mutton-biryani',
  'chicken fried rice': 'chicken-fried-rice',
  'chicken friedrice': 'chicken-fried-rice',
  'chicken 65': 'chicken-65',
  'chicken 65 dry': 'chicken-65',
  'egg fried rice': 'egg-fried-rice',
  'egg friedrice': 'egg-fried-rice',
  'egg rice': 'egg-fried-rice',
  'fish curry': 'fish-curry',
  'meen curry': 'fish-curry',
  'meen kulambu': 'fish-curry',
  'fish kulambu': 'fish-curry',
  'prawn masala': 'prawn-masala',
  'prawns masala': 'prawn-masala',
  'prawn curry': 'prawn-masala',
  'french fries': 'french-fries',
  'french fry': 'french-fries',
  'fries': 'french-fries',
  'veg burger': 'veg-burger',
  'vegetable burger': 'veg-burger',
  'veggie burger': 'veg-burger',
  'gulab jamun': 'gulab-jamun',
  'gulabjamun': 'gulab-jamun'
};

function normalizeName(name = "") {
  return String(name)
    .toLowerCase()
    .trim()
    .replace(/&/g, "and")
    .replace(/[^a-z0-9 ]/g, " ")
    .replace(/\s+/g, " ");
}

function getFoodImage(name) {
  const normalized = normalizeName(name);
  const file = FOOD_ALIASES[normalized];
  return file ? FOOD_IMAGES[file] : null;
}

function FoodImage({ name }) {
  const [failed, setFailed] = useState(false);
  const image = getFoodImage(name);

  useEffect(() => {
    setFailed(false);
  }, [image]);

  if (!image || failed) {
    return (
      <div className="food-image-placeholder" role="img" aria-label={`${name} image unavailable`}>
        <span>🍽️</span>
        <small>{name}</small>
      </div>
    );
  }

  return (
    <img
      src={image}
      alt={name}
      className="food-image"
      loading="lazy"
      onError={() => setFailed(true)}
    />
  );
}

// =====================================
// RESTAURANT IMAGES
// =====================================

const RESTAURANT_IMAGES = [
  "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=800",
  "https://images.unsplash.com/photo-1514933651103-005eec06c04b?w=800",
  "https://images.unsplash.com/photo-1414235077428-338989a2e8c0?w=800",
  "https://images.unsplash.com/photo-1555396273-367ea4eb4db5?w=800",
  "https://images.unsplash.com/photo-1559339352-11d035aa65de?w=800"
];

function RestaurantImage({ restaurant }) {
  const [failed, setFailed] = useState(false);
  const index = (Number(restaurant.id || 1) - 1) % RESTAURANT_IMAGES.length;

  if (failed) {
    return <div className="restaurant-image-placeholder">🍴 Restaurant</div>;
  }

  return (
    <img
      src={RESTAURANT_IMAGES[index]}
      alt={restaurant.name}
      className="restaurant-image"
      loading="lazy"
      onError={() => setFailed(true)}
    />
  );
}

// =====================================
// MAIN APP
// =====================================

export default function App() {
  const [token, setToken] = useState(
    localStorage.getItem("twiggy_token") || ""
  );

  const [user, setUser] = useState(null);
  const [authMode, setAuthMode] = useState("login");

  const [authData, setAuthData] = useState({
    name: "",
    email: "",
    password: ""
  });

  const [restaurants, setRestaurants] = useState([]);
  const [dishes, setDishes] = useState([]);
  const [selectedRestaurant, setSelectedRestaurant] = useState(null);

  const [cart, setCart] = useState(null);
  const [orders, setOrders] = useState([]);
  const [trackingData, setTrackingData] = useState(null);

  const [page, setPage] = useState("home");
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const [chatInput, setChatInput] = useState("");
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content: "Hello! Welcome to Twiggy Genie. How can I help you?"
    }
  ]);

  // =====================================
  // API HELPER
  // =====================================

  async function request(path, options = {}, useAuth = true) {
    const headers = {
      "Content-Type": "application/json",
      ...(options.headers || {})
    };

    if (useAuth && token) {
      headers.Authorization = `Bearer ${token}`;
    }

    const response = await fetch(`${API}${path}`, {
      ...options,
      headers
    });

    const responseText = await response.text();
    let data = {};

    try {
      data = responseText ? JSON.parse(responseText) : {};
    } catch {
      data = { detail: responseText };
    }

    if (!response.ok) {
      throw new Error(data.detail || data.message || "API request failed");
    }

    return data;
  }

  // =====================================
  // AUTH
  // =====================================

  async function handleAuth(e) {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      if (authMode === "register") {
        await request(
          "/auth/register",
          {
            method: "POST",
            body: JSON.stringify({
              name: authData.name,
              email: authData.email,
              password: authData.password
            })
          },
          false
        );
      }

      const formData = new URLSearchParams();
      formData.append("username", authData.email);
      formData.append("password", authData.password);

      const response = await fetch(`${API}/auth/login`, {
        method: "POST",
        headers: {
          "Content-Type": "application/x-www-form-urlencoded"
        },
        body: formData
      });

      const result = await response.json();

      if (!response.ok) {
        throw new Error(result.detail || "Login failed");
      }

      const newToken = result.access_token || result.token;

      if (!newToken) {
        throw new Error("Access token missing");
      }

      localStorage.setItem("twiggy_token", newToken);
      setToken(newToken);

      const profileResponse = await fetch(`${API}/auth/profile`, {
        headers: {
          Authorization: `Bearer ${newToken}`
        }
      });

      if (profileResponse.ok) {
        setUser(await profileResponse.json());
      } else {
        setUser({
          name: authData.name || authData.email.split("@")[0],
          email: authData.email
        });
      }

      setPage("home");
      setMessage("Welcome to Twiggy Genie!");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  function logout() {
    localStorage.removeItem("twiggy_token");
    setToken("");
    setUser(null);
    setCart(null);
    setOrders([]);
    setPage("home");
  }

  // =====================================
  // RESTAURANTS
  // =====================================

  async function loadRestaurants() {
    try {
      const data = await request("/restaurants/", {}, false);

      setRestaurants(
        Array.isArray(data) ? data : data.restaurants || []
      );
    } catch (err) {
      setError(err.message);
    }
  }

  async function openRestaurant(restaurant) {
    setSelectedRestaurant(restaurant);
    setPage("menu");
    setLoading(true);
    setError("");

    try {
      const data = await request(
        `/dishes/?restaurant_id=${restaurant.id}`,
        {},
        false
      );

      setDishes(
        Array.isArray(data) ? data : data.dishes || []
      );
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  // =====================================
  // CART
  // =====================================

  const cartItems = cart?.items || cart?.cart_items || [];

  const cartTotal = cartItems.reduce(
    (total, item) =>
      total +
      Number(item.subtotal || item.price * item.quantity || 0),
    0
  );

  async function loadCart() {
    if (!token) return;

    try {
      setCart(await request("/cart/"));
    } catch (err) {
      console.log(err.message);
    }
  }

  async function addToCart(dish) {
    if (!token) {
      setPage("login");
      setError("Please login before adding items.");
      return;
    }

    try {
      await request("/cart/add", {
        method: "POST",
        body: JSON.stringify({
          restaurant_id: selectedRestaurant.id,
          dish_id: dish.id,
          quantity: 1
        })
      });

      await loadCart();
      setMessage(`${dish.name} added to cart!`);
    } catch (err) {
      setError(err.message);
    }
  }

  async function clearCart() {
    try {
      await request("/cart/clear", {
        method: "DELETE"
      });

      setCart(null);
      setMessage("Cart cleared.");
    } catch (err) {
      setError(err.message);
    }
  }

  // =====================================
  // CHECKOUT
  // =====================================

  async function checkout() {
    if (!cartItems.length) {
      setError("Your cart is empty.");
      return;
    }

    try {
      setLoading(true);

      const preview = await request("/orders/preview", {
        method: "POST"
      });

      const confirmed = window.confirm(
        `Order total: ₹${preview.total_price}\nConfirm your order?`
      );

      if (!confirmed) return;

      const result = await request("/orders/place", {
        method: "POST",
        body: JSON.stringify({
          confirmation_id: preview.confirmation_id,
          confirm_large_order: true
        })
      });

      setMessage(
        `Order placed successfully! Order ID: ${result.order_id}`
      );

      await loadCart();
      await loadOrders();
      setPage("orders");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  // =====================================
  // ORDERS
  // =====================================

  async function loadOrders() {
    if (!token) return;

    try {
      const data = await request("/orders/");

      setOrders(
        Array.isArray(data) ? data : data.orders || []
      );
    } catch (err) {
      setError(err.message);
    }
  }

  async function trackOrder(order) {
    try {
      setLoading(true);

      const data = await request(
        `/orders/${order.order_id || order.id}`
      );

      setTrackingData(data);
      setPage("tracking");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  // =====================================
  // AI CHAT
  // =====================================

  async function sendMessage(e) {
    e.preventDefault();

    if (!chatInput.trim()) return;

    const question = chatInput.trim();

    setMessages(prev => [
      ...prev,
      { role: "user", content: question }
    ]);

    setChatInput("");
    setLoading(true);

    try {
      const response = await request("/ai/chat", {
        method: "POST",
        body: JSON.stringify({
          message: question
        })
      });

      setMessages(prev => [
        ...prev,
        {
          role: "assistant",
          content:
            response.response ||
            response.message ||
            response.reply ||
            "No response received."
        }
      ]);
    } catch (err) {
      setMessages(prev => [
        ...prev,
        {
          role: "assistant",
          content: err.message
        }
      ]);
    } finally {
      setLoading(false);
    }
  }

  // =====================================
  // EFFECTS
  // =====================================

  useEffect(() => {
    loadRestaurants();
  }, []);

  useEffect(() => {
    if (token) {
      loadCart();

      request("/auth/profile")
        .then(setUser)
        .catch(() => setUser(null));
    }
  }, [token]);

  useEffect(() => {
    if (page === "orders" && token) {
      loadOrders();
    }
  }, [page, token]);

  // =====================================
  // AUTH PAGE
  // =====================================

  if (!token && page === "login") {
    return (
      <div className="app-container">
        <h1>🍔 Twiggy Genie</h1>

        <form onSubmit={handleAuth}>
          <h2>
            {authMode === "login" ? "Login" : "Register"}
          </h2>

          {error && <p className="error">{error}</p>}

          {authMode === "register" && (
            <input
              placeholder="Name"
              required
              value={authData.name}
              onChange={e =>
                setAuthData({
                  ...authData,
                  name: e.target.value
                })
              }
            />
          )}

          <input
            type="email"
            placeholder="Email"
            required
            value={authData.email}
            onChange={e =>
              setAuthData({
                ...authData,
                email: e.target.value
              })
            }
          />

          <input
            type="password"
            placeholder="Password"
            required
            value={authData.password}
            onChange={e =>
              setAuthData({
                ...authData,
                password: e.target.value
              })
            }
          />

          <button disabled={loading}>
            {loading
              ? "Please wait..."
              : authMode === "login"
              ? "Login"
              : "Register"}
          </button>

          <button
            type="button"
            onClick={() =>
              setAuthMode(
                authMode === "login" ? "register" : "login"
              )
            }
          >
            Switch to{" "}
            {authMode === "login" ? "Register" : "Login"}
          </button>

          <button
            type="button"
            onClick={() => setPage("home")}
          >
            Back Home
          </button>
        </form>
      </div>
    );
  }

  // =====================================
  // MAIN UI
  // =====================================

  return (
    <div className="app-container">
      <header className="navbar">
        <h1>🍔 Twiggy Genie</h1>

        <nav>
          <button onClick={() => setPage("home")}>
            Home
          </button>

          <button onClick={() => setPage("cart")}>
            Cart ({cartItems.length})
          </button>

          {token ? (
            <>
              <button onClick={() => setPage("orders")}>
                My Orders
              </button>

              <button onClick={() => setPage("ai")}>
                AI Assistant
              </button>

              <button onClick={logout}>
                Logout
              </button>
            </>
          ) : (
            <button onClick={() => setPage("login")}>
              Login
            </button>
          )}
        </nav>
      </header>

      <main className="main-content">
        {message && (
          <p className="success">
            {message}
            <button onClick={() => setMessage("")}>
              ×
            </button>
          </p>
        )}

        {error && (
          <p className="error">
            {error}
            <button onClick={() => setError("")}>
              ×
            </button>
          </p>
        )}

        {/* HOME */}

        {page === "home" && (
          <>
            <section className="hero">
              <h2>
                Delicious Food Delivered to Your Doorstep!
              </h2>

              <p>
                Discover restaurants and order your favourite food.
              </p>
            </section>

            <h2>Popular Restaurants</h2>

            <div className="restaurant-grid">
              {restaurants.map(restaurant => (
                <div
                  className="restaurant-card"
                  key={restaurant.id}
                >
                  <RestaurantImage restaurant={restaurant} />

                  <div className="restaurant-details">
                    <h3>{restaurant.name}</h3>

                    <p>{restaurant.cuisine}</p>

                    <p>📍 {restaurant.city}</p>

                    <p>
                      ⭐ {restaurant.rating || 4.0}
                    </p>

                    <button
                      onClick={() => openRestaurant(restaurant)}
                    >
                      View Menu
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </>
        )}

        {/* MENU */}

        {page === "menu" && (
          <>
            <button onClick={() => setPage("home")}>
              ← Back
            </button>

            <h2>{selectedRestaurant?.name} Menu</h2>

            {loading ? (
              <p>Loading menu...</p>
            ) : (
              <div className="food-grid">
                {dishes
                  .filter(dish => dish.is_available !== false)
                  .map(dish => (
                    <div
                      className="food-card"
                      key={dish.id}
                    >
                      <FoodImage name={dish.name} />

                      <div className="food-details">
                        <h3>{dish.name}</h3>

                        <p>{dish.description}</p>

                        <p>
                          {dish.is_veg
                            ? "🟢 Veg"
                            : "🔴 Non-Veg"}
                        </p>

                        <strong>₹{dish.price}</strong>

                        <button
                          onClick={() => addToCart(dish)}
                        >
                          + Add to Cart
                        </button>
                      </div>
                    </div>
                  ))}
              </div>
            )}
          </>
        )}

        {/* CART */}

        {page === "cart" && (
          <>
            <h2>🛒 Your Cart</h2>

            {!token ? (
              <button onClick={() => setPage("login")}>
                Login
              </button>
            ) : cartItems.length === 0 ? (
              <p>Your cart is empty.</p>
            ) : (
              <>
                {cartItems.map((item, index) => (
                  <div
                    className="cart-item"
                    key={item.id || index}
                  >
                    <span>
                      {item.dish_name || item.name}
                    </span>

                    <span>
                      {item.quantity} × ₹{item.price}
                    </span>

                    <strong>
                      ₹
                      {item.subtotal ||
                        item.price * item.quantity}
                    </strong>
                  </div>
                ))}

                <h3>
                  Total: ₹{cartTotal.toFixed(2)}
                </h3>

                <button
                  onClick={checkout}
                  disabled={loading}
                >
                  {loading
                    ? "Processing..."
                    : "Place Order"}
                </button>

                <button onClick={clearCart}>
                  Clear Cart
                </button>
              </>
            )}
          </>
        )}

        {/* ORDER HISTORY */}

        {page === "orders" && (
          <>
            <h2>📦 My Orders</h2>

            {orders.length === 0 ? (
              <p>No orders found.</p>
            ) : (
              orders.map(order => (
                <div
                  className="order-card"
                  key={order.order_id || order.id}
                >
                  <h3>
                    Order #{order.order_id || order.id}
                  </h3>

                  <p>Total: ₹{order.total_price}</p>

                  <p>Status: {order.status}</p>

                  {order.items?.map((item, index) => (
                    <p key={index}>
                      {item.dish_name} × {item.quantity}
                    </p>
                  ))}

                  <button
                    onClick={() => trackOrder(order)}
                  >
                    Track Order
                  </button>
                </div>
              ))
            )}
          </>
        )}

        {/* TRACKING */}

        {page === "tracking" && (
          <>
            <h2>📍 Track Your Order</h2>

            {trackingData && (
              <div className="order-card">
                <h3>
                  Order #{trackingData.order_id}
                </h3>

                <h3>
                  Status: {trackingData.status}
                </h3>

                {[
                  "PLACED",
                  "ACCEPTED",
                  "PREPARING",
                  "OUT_FOR_DELIVERY",
                  "DELIVERED"
                ].map((status, index, statuses) => {
                  const current = statuses.indexOf(
                    trackingData.status
                  );

                  return (
                    <p key={status}>
                      {index <= current ? "✅" : "⚪"}{" "}
                      {status.replaceAll("_", " ")}
                    </p>
                  );
                })}

                {trackingData.delivery_partner && (
                  <p>
                    Delivery Partner:{" "}
                    {trackingData.delivery_partner.name}
                  </p>
                )}
              </div>
            )}

            <button onClick={() => setPage("orders")}>
              Back to Orders
            </button>
          </>
        )}

        {/* AI ASSISTANT */}

        {page === "ai" && (
          <>
            <h2>🤖 AI Food Assistant</h2>

            <div className="chat-container">
              {messages.map((msg, index) => (
                <div
                  className="chat-message"
                  key={index}
                >
                  <strong>
                    {msg.role === "user"
                      ? "You"
                      : "AI Assistant"}
                  </strong>

                  <p>{msg.content}</p>
                </div>
              ))}
            </div>

            <form onSubmit={sendMessage}>
              <input
                value={chatInput}
                onChange={e =>
                  setChatInput(e.target.value)
                }
                placeholder="Ask something..."
              />

              <button disabled={loading}>
                Send
              </button>
            </form>
          </>
        )}
      </main>

      <footer>
        <h3>🍔 Twiggy Genie</h3>
        <p>Discover. Order. Enjoy.</p>
        <p>© 2026 Twiggy Genie</p>
      </footer>
    </div>
  );
}
