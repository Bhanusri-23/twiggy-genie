
import { useEffect, useState } from "react";
import "./App.css";

const API = "https://twiggy-genie-api-4ppz.onrender.com";

// FOOD IMAGES
const FOOD_IMAGES = {
  biryani: [
    "https://images.unsplash.com/photo-1589302168068-964664d93dc0?auto=format&fit=crop&w=900&q=85",
    "https://images.unsplash.com/photo-1563379091339-03246963d96c?auto=format&fit=crop&w=900&q=85",
  ],
  peanut: [
    "https://images.unsplash.com/photo-1567337710282-00832b415979?auto=format&fit=crop&w=900&q=85",
  ],
  paneer: [
    "https://images.unsplash.com/photo-1631452180519-c014fe946bc7?auto=format&fit=crop&w=900&q=85",
    "https://images.unsplash.com/photo-1603894584373-5ac82b2ae398?auto=format&fit=crop&w=900&q=85",
  ],
  friedRice: [
    "https://images.unsplash.com/photo-1603133872878-684f208fb84b?auto=format&fit=crop&w=900&q=85",
  ],
  dosa: [
    "https://images.unsplash.com/photo-1668236543090-82eba5ee5976?auto=format&fit=crop&w=900&q=85",
  ],
  idli: [
    "https://images.unsplash.com/photo-1589301760014-d929f3979dbc?auto=format&fit=crop&w=900&q=85",
  ],
  burger: [
    "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?auto=format&fit=crop&w=900&q=85",
  ],
  fries: [
    "https://images.unsplash.com/photo-1573080496219-bb080dd4f877?auto=format&fit=crop&w=900&q=85",
  ],
  dessert: [
    "https://images.unsplash.com/photo-1551024506-0bccd828d307?auto=format&fit=crop&w=900&q=85",
  ],
  beverage: [
    "https://images.unsplash.com/photo-1544145945-f90425340c7e?auto=format&fit=crop&w=900&q=85",
  ],
  noodles: [
    "https://images.unsplash.com/photo-1569718212165-3a8278d5f624?auto=format&fit=crop&w=900&q=85",
  ],
  salad: [
    "https://images.unsplash.com/photo-1512621776951-a57141f2eefd?auto=format&fit=crop&w=900&q=85",
  ],
};

const RESTAURANT_IMAGES = [
  "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=1000&auto=format&fit=crop&q=85",
  "https://images.unsplash.com/photo-1555396273-367ea4eb4db5?w=1000&auto=format&fit=crop&q=85",
  "https://images.unsplash.com/photo-1414235077428-338989a2e8c0?w=1000&auto=format&fit=crop&q=85",
];

// SELECT FOOD IMAGE BASED ON DISH NAME AND CATEGORY
function getDishImages(dish) {
  const name = (dish.name || "").toLowerCase();
  const category = (dish.category || "").toLowerCase();

  // Database image has first priority
  if (dish.image_url) {
    return [dish.image_url];
  }

  // Specific dish matching
  if (name.includes("biryani")) return FOOD_IMAGES.biryani;
  if (name.includes("paneer")) return FOOD_IMAGES.paneer;
  if (name.includes("peanut")) return FOOD_IMAGES.peanut;

  if (
    name.includes("fried rice") ||
    name.includes("rice")
  ) {
    return FOOD_IMAGES.friedRice;
  }

  if (name.includes("dosa")) return FOOD_IMAGES.dosa;
  if (name.includes("idli")) return FOOD_IMAGES.idli;
  if (name.includes("burger")) return FOOD_IMAGES.burger;
  if (name.includes("fries")) return FOOD_IMAGES.fries;

  if (
    name.includes("noodles") ||
    name.includes("chow mein")
  ) {
    return FOOD_IMAGES.noodles;
  }

  if (
    name.includes("salad") ||
    name.includes("raita")
  ) {
    return FOOD_IMAGES.salad;
  }

  if (
    name.includes("gulab") ||
    name.includes("jamun") ||
    name.includes("ice cream") ||
    name.includes("cake") ||
    name.includes("sweet") ||
    name.includes("dessert")
  ) {
    return FOOD_IMAGES.dessert;
  }

  if (
    name.includes("juice") ||
    name.includes("coffee") ||
    name.includes("tea") ||
    name.includes("drink") ||
    name.includes("lassi")
  ) {
    return FOOD_IMAGES.beverage;
  }

  // Category-based fallback
  if (category.includes("dessert")) return FOOD_IMAGES.dessert;
  if (category.includes("beverage")) return FOOD_IMAGES.beverage;
  if (category.includes("drink")) return FOOD_IMAGES.beverage;
  if (category.includes("snack")) return FOOD_IMAGES.fries;
  if (category.includes("breakfast")) return FOOD_IMAGES.dosa;
  if (category.includes("starter")) return FOOD_IMAGES.paneer;
  if (category.includes("salad")) return FOOD_IMAGES.salad;
  if (category.includes("noodle")) return FOOD_IMAGES.noodles;

  // General fallback for dishes without a matching category
  return FOOD_IMAGES.paneer;
}

// FOOD IMAGE COMPONENT
function FoodImage({ dish }) {
  const images = getDishImages(dish);
  const [imageIndex, setImageIndex] = useState(0);

  useEffect(() => {
    setImageIndex(0);
  }, [dish.id, dish.name, dish.image_url]);

  const image = images[imageIndex];

  return (
    <div className="dish-cover">
      {image && imageIndex < images.length ? (
        <img
          src={image}
          alt={dish.name}
          className="food-photo"
          loading="lazy"
          onError={() => {
            setImageIndex((previous) => previous + 1);
          }}
        />
      ) : (
        <span className="food-fallback">
          {dish.name?.toLowerCase().includes("dosa")
            ? "🥞"
            : dish.name?.toLowerCase().includes("idli")
            ? "🍲"
            : dish.name?.toLowerCase().includes("burger")
            ? "🍔"
            : dish.name?.toLowerCase().includes("fries")
            ? "🍟"
            : dish.name?.toLowerCase().includes("peanut")
            ? "🥜"
            : dish.is_veg
            ? "🥗"
            : "🍗"}
        </span>
      )}

      <span className="veg-indicator">
        <span className={dish.is_veg ? "veg-dot" : "nonveg-dot"} />
        {dish.is_veg ? "VEG" : "NON-VEG"}
      </span>
    </div>
  );
}

// RESTAURANT IMAGE COMPONENT
function RestaurantImage({ restaurant, index }) {
  const [failed, setFailed] = useState(false);

  const image =
    restaurant.image_url ||
    RESTAURANT_IMAGES[index % RESTAURANT_IMAGES.length];

  return (
    <div className="restaurant-cover">
      {!failed ? (
        <img
          src={image}
          alt={restaurant.name}
          className="restaurant-photo"
          loading="lazy"
          onError={() => setFailed(true)}
        />
      ) : (
        <span className="restaurant-fallback">🍽️</span>
      )}
    </div>
  );
}

function App() {
  const [token, setToken] = useState(
    localStorage.getItem("twiggy_token") || ""
  );

  const [user, setUser] = useState(null);
  const [authMode, setAuthMode] = useState("login");

  const [authData, setAuthData] = useState({
    name: "",
    email: "",
    password: "",
    city: "Chennai",
    diet: "veg",
    allergens: "",
    budget: 500,
  });

  const [page, setPage] = useState("restaurants");
  const [restaurants, setRestaurants] = useState([]);
  const [dishes, setDishes] = useState([]);
  const [selectedRestaurant, setSelectedRestaurant] = useState(null);

  const [cart, setCart] = useState({
    items: [],
    total_price: 0,
  });

  const [orders, setOrders] = useState([]);
  const [trackingOrder, setTrackingOrder] = useState(null);
  const [trackingData, setTrackingData] = useState(null);

  const [message, setMessage] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // API REQUEST
  async function request(path, options = {}, useAuth = true) {
    const headers = { ...(options.headers || {}) };

    if (useAuth && token) {
      headers.Authorization = `Bearer ${token}`;
    }

    const response = await fetch(`${API}${path}`, {
      ...options,
      headers,
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
      throw new Error(
        data.detail || data.message || "Request failed"
      );
    }

    return data;
  }

  // LOGIN AND REGISTER
  async function handleAuth(e) {
    e.preventDefault();
    setLoading(true);
    setError("");

    try {
      if (authMode === "register") {
        await request(
          "/auth/register",
          {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              name: authData.name,
              email: authData.email,
              password: authData.password,
              city: authData.city,
              diet: authData.diet,
              allergens: authData.allergens,
              budget: Number(authData.budget),
            }),
          },
          false
        );
      }

      const form = new URLSearchParams();
      form.append("username", authData.email);
      form.append("password", authData.password);

      const data = await request(
        "/auth/login",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/x-www-form-urlencoded",
          },
          body: form,
        },
        false
      );

      localStorage.setItem("twiggy_token", data.access_token);
      setToken(data.access_token);

      setUser({
        name: data.name,
        email: data.email,
        user_id: data.user_id,
      });

      setPage("restaurants");
      setError("");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  // LOGOUT
  function logout() {
    localStorage.removeItem("twiggy_token");
    setToken("");
    setUser(null);
    setCart({ items: [], total_price: 0 });
    setOrders([]);
    setTrackingOrder(null);
    setTrackingData(null);
    setMessages([]);
    setPage("restaurants");
    setError("");
  }

  // LOAD RESTAURANTS
  async function loadRestaurants() {
    try {
      const data = await request("/restaurants/", {}, false);
      setRestaurants(Array.isArray(data) ? data : []);
    } catch (err) {
      setError(err.message);
    }
  }

  // LOAD DISHES
  async function loadDishes(restaurant) {
    setSelectedRestaurant(restaurant);
    setDishes([]);
    setPage("menu");
    setError("");

    try {
      const data = await request(
        `/dishes/?restaurant_id=${restaurant.id}`,
        {},
        false
      );

      setDishes(Array.isArray(data) ? data : []);
    } catch (err) {
      setError(err.message);
    }
  }

  // LOAD CART
  async function loadCart() {
    if (!token) return;

    try {
      const data = await request("/cart/");

      setCart({
        items: data.items || [],
        total_price: data.total_price || 0,
        restaurant_id: data.restaurant_id,
      });
    } catch (err) {
      setError(err.message);
    }
  }

  // ADD TO CART
  async function addToCart(dish) {
    setError("");

    try {
      await request("/cart/add", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          restaurant_id:
            dish.restaurant_id || selectedRestaurant?.id,
          dish_id: dish.id,
          quantity: 1,
        }),
      });

      await loadCart();
      setPage("cart");
    } catch (err) {
      setError(err.message);
    }
  }

  // CLEAR CART
  async function clearCart() {
    try {
      await request("/cart/clear", { method: "DELETE" });
      setCart({ items: [], total_price: 0 });
    } catch (err) {
      setError(err.message);
    }
  }

  // CHECKOUT
  async function checkout() {
    setError("");

    try {
      const preview = await request("/orders/preview", {
        method: "POST",
      });

      const confirmed = window.confirm(
        `Restaurant: ${preview.restaurant}\n` +
        `Order Total: ₹${preview.total_price}\n\n` +
        "Do you want to place this order?"
      );

      if (!confirmed) return;

      const result = await request("/orders/place", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          confirmation_id: preview.confirmation_id,
          confirm_large_order: preview.total_price > 2000,
        }),
      });

      alert(
        `Order placed successfully! Order ID: ${
          result.order_id || result.id || "Created"
        }`
      );

      await loadCart();
      await loadOrders();

      setTrackingOrder(null);
      setTrackingData(null);
      setPage("orders");
    } catch (err) {
      setError(err.message);
    }
  }

  // ORDER HISTORY
  async function loadOrders() {
    try {
      const data = await request("/orders/");
      setOrders(Array.isArray(data) ? data : []);
      setError("");
    } catch (err) {
      setOrders([]);
      setError(err.message);
    }
  }

  // TRACK ORDER
  async function trackOrder(orderId) {
    setTrackingOrder(orderId);
    setTrackingData(null);
    setError("");

    try {
      const data = await request(`/orders/${orderId}`);
      setTrackingData(data);
    } catch (err) {
      setError(err.message);
      setTrackingOrder(null);
    }
  }

  // AI ASSISTANT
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
      const data = await request("/ai/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: userMessage }),
      });

      setMessages((prev) => [
        ...prev,
        {
          sender: "bot",
          text: data.reply || "No response received.",
        },
      ]);

      await loadCart();
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { sender: "bot", text: `Sorry! ${err.message}` },
      ]);
    } finally {
      setLoading(false);
    }
  }

  // INITIAL LOAD
  useEffect(() => {
    loadRestaurants();
  }, []);

  useEffect(() => {
    if (!token) return;

    request("/auth/profile")
      .then((data) => {
        setUser({
          name: data.name,
          email: data.email,
          user_id: data.user_id,
        });
      })
      .catch(() => logout());

    loadCart();
  }, [token]);

  useEffect(() => {
    if (page === "orders" && token) {
      loadOrders();
    }
  }, [page, token]);

  // AUTH PAGE
  if (!token) {
    return (
      <div className="auth-page">
        <form className="auth-card" onSubmit={handleAuth}>
          <div className="auth-logo">🍽️</div>
          <h1>Twiggy Genie</h1>
          <p>Your AI-powered food ordering assistant</p>

          <div className="auth-tabs">
            <button
              type="button"
              className={authMode === "login" ? "selected" : ""}
              onClick={() => {
                setAuthMode("login");
                setError("");
              }}
            >
              Login
            </button>

            <button
              type="button"
              className={authMode === "register" ? "selected" : ""}
              onClick={() => {
                setAuthMode("register");
                setError("");
              }}
            >
              Register
            </button>
          </div>

          {authMode === "register" && (
            <input
              placeholder="Full name"
              value={authData.name}
              onChange={(e) =>
                setAuthData({ ...authData, name: e.target.value })
              }
              required
            />
          )}

          <input
            type="email"
            placeholder="Email address"
            value={authData.email}
            onChange={(e) =>
              setAuthData({ ...authData, email: e.target.value })
            }
            required
          />

          <input
            type="password"
            placeholder="Password"
            value={authData.password}
            onChange={(e) =>
              setAuthData({ ...authData, password: e.target.value })
            }
            required
          />

          {authMode === "register" && (
            <>
              <input
                placeholder="City"
                value={authData.city}
                onChange={(e) =>
                  setAuthData({ ...authData, city: e.target.value })
                }
                required
              />

              <label className="form-label">Food preference</label>

              <select
                value={authData.diet}
                onChange={(e) =>
                  setAuthData({ ...authData, diet: e.target.value })
                }
              >
                <option value="veg">Vegetarian</option>
                <option value="jain">Jain</option>
                <option value="eggetarian">Eggetarian</option>
                <option value="nonveg">Non-vegetarian</option>
              </select>

              <input
                placeholder="Allergens (if any)"
                value={authData.allergens}
                onChange={(e) =>
                  setAuthData({ ...authData, allergens: e.target.value })
                }
              />

              <input
                type="number"
                min="1"
                placeholder="Food budget"
                value={authData.budget}
                onChange={(e) =>
                  setAuthData({ ...authData, budget: e.target.value })
                }
                required
              />
            </>
          )}

          {error && <p className="error-text">{error}</p>}

          <button
            className="primary-button auth-submit"
            disabled={loading}
          >
            {loading
              ? "Please wait..."
              : authMode === "login"
              ? "Login"
              : "Create account"}
          </button>
        </form>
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

        <p className="sidebar-heading">MENU</p>

        <button
          className={`side-link ${page === "restaurants" ? "active" : ""}`}
          onClick={() => setPage("restaurants")}
        >
          🍴 Restaurants
        </button>

        <button
          className={`side-link ${page === "cart" ? "active" : ""}`}
          onClick={() => {
            loadCart();
            setPage("cart");
          }}
        >
          🛒 My Cart
        </button>

        <button
          className={`side-link ${page === "orders" ? "active" : ""}`}
          onClick={() => setPage("orders")}
        >
          📦 My Orders
        </button>

        <button
          className={`side-link ${page === "assistant" ? "active" : ""}`}
          onClick={() => setPage("assistant")}
        >
          💬 AI Assistant
        </button>

        <div className="profile">
          <div className="avatar">
            {user?.name?.charAt(0)?.toUpperCase() || "U"}
          </div>

          <div className="profile-details">
            <strong>{user?.name || "Food Lover"}</strong>
            <small>{user?.email || "Welcome"}</small>
          </div>
        </div>

        <button className="logout-button" onClick={logout}>
          Logout
        </button>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <h3>
              {page === "restaurants" && "Discover Restaurants"}
              {page === "menu" && selectedRestaurant?.name}
              {page === "cart" && "Your Cart"}
              {page === "orders" && "My Orders"}
              {page === "assistant" && "AI Food Assistant"}
            </h3>

            <span className="online">● Twiggy Genie is ready</span>
          </div>

          <div className="topbar-right">📍 Chennai</div>
        </header>

        {error && <p className="error-banner">{error}</p>}

        {/* RESTAURANTS */}
        {page === "restaurants" && (
          <section className="content-section">
            <div className="hero-heading">
              <span className="eyebrow">GOOD FOOD, GOOD MOOD</span>
              <h1>What are you craving today?</h1>
              <p className="section-subtitle">
                Explore restaurants and discover your next meal.
              </p>
            </div>

            <div className="restaurant-grid">
              {restaurants.map((restaurant, index) => (
                <article
                  className="restaurant-card"
                  key={restaurant.id}
                >
                  <RestaurantImage
                    restaurant={restaurant}
                    index={index}
                  />

                  <div className="restaurant-info">
                    <h3>{restaurant.name}</h3>

                    <p>
                      {restaurant.cuisine || "Food & Dining"}
                    </p>

                    <div className="restaurant-meta">
                      <span>⭐ {restaurant.rating ?? "New"}</span>
                      <span>
                        🕒 {restaurant.delivery_time ?? "--"} min
                      </span>
                    </div>

                    <span
                      className={
                        restaurant.is_open
                          ? "open-label"
                          : "closed-label"
                      }
                    >
                      {restaurant.is_open
                        ? "● Open now"
                        : "● Closed"}
                    </span>

                    <button
                      className="primary-button"
                      disabled={!restaurant.is_open}
                      onClick={() => loadDishes(restaurant)}
                    >
                      View Menu →
                    </button>
                  </div>
                </article>
              ))}
            </div>

            {restaurants.length === 0 && (
              <div className="empty-state">
                <span>🍽️</span>
                <h3>No restaurants found</h3>
                <p>Add a restaurant in the backend first.</p>
              </div>
            )}
          </section>
        )}

        {/* MENU */}
        {page === "menu" && (
          <section className="content-section">
            <button
              className="back-button"
              onClick={() => setPage("restaurants")}
            >
              ← Back to restaurants
            </button>

            <div className="hero-heading menu-heading">
              <span className="eyebrow">FRESHLY MADE FOR YOU</span>
              <h1>{selectedRestaurant?.name}</h1>

              <p className="section-subtitle">
                {selectedRestaurant?.cuisine} ·{" "}
                {selectedRestaurant?.city}
              </p>
            </div>

            <div className="dish-grid">
              {dishes
                .filter((dish) => dish.is_available)
                .map((dish) => (
                  <article className="dish-card" key={dish.id}>
                    <FoodImage dish={dish} />

                    <div className="dish-info">
                      <span className="dish-category">
                        {dish.category || "Popular dish"}
                      </span>

                      <h3>{dish.name}</h3>

                      <p>
                        {dish.description ||
                          "Delicious food made fresh."}
                      </p>

                      <div className="dish-bottom">
                        <strong>₹{dish.price}</strong>

                        <button
                          className="add-button"
                          onClick={() => addToCart(dish)}
                        >
                          Add +
                        </button>
                      </div>
                    </div>
                  </article>
                ))}
            </div>

            {dishes.filter((dish) => dish.is_available).length === 0 && (
              <div className="empty-state">
                <span>🍛</span>
                <h3>No dishes available</h3>
                <p>Add available dishes to this restaurant in the backend.</p>
              </div>
            )}
          </section>
        )}

        {/* CART */}
        {page === "cart" && (
          <section className="content-section">
            <div className="hero-heading">
              <span className="eyebrow">ALMOST THERE</span>
              <h1>Your food cart 🛒</h1>
            </div>

            {cart.items.length === 0 ? (
              <div className="empty-state">
                <span>🛒</span>
                <h3>Your cart is empty</h3>
                <p>
                  Explore restaurants and add some delicious food!
                </p>

                <button
                  className="primary-button"
                  onClick={() => setPage("restaurants")}
                >
                  Explore restaurants
                </button>
              </div>
            ) : (
              <div className="cart-content">
                {cart.items.map((item) => (
                  <div className="cart-row" key={item.dish_id}>
                    <div>
                      <strong>{item.dish_name}</strong>
                      <p>
                        ₹{item.price} × {item.quantity}
                      </p>
                    </div>

                    <strong>₹{item.subtotal}</strong>
                  </div>
                ))}

                <div className="cart-total">
                  <strong>Total</strong>
                  <strong>₹{cart.total_price}</strong>
                </div>

                <button
                  className="primary-button"
                  onClick={checkout}
                >
                  Proceed to checkout →
                </button>

                <button
                  className="secondary-button"
                  onClick={clearCart}
                >
                  Clear cart
                </button>
              </div>
            )}
          </section>
        )}

        {/* ORDERS */}
        {page === "orders" && (
          <section className="content-section">
            <div className="hero-heading">
              <span className="eyebrow">YOUR FOOD JOURNEY</span>
              <h1>Your orders 📦</h1>

              <button
                className="secondary-button"
                onClick={loadOrders}
              >
                ↻ Refresh Orders
              </button>
            </div>

            {orders.length === 0 ? (
              <div className="empty-state">
                <span>📦</span>
                <h3>No orders to display yet</h3>
                <p>Your placed orders will appear here.</p>
              </div>
            ) : (
              <div className="orders-list">
                {orders.map((order) => (
                  <article
                    className="order-card"
                    key={order.order_id}
                  >
                    <div className="order-card-header">
                      <div>
                        <span className="eyebrow">ORDER ID</span>
                        <h3>#{order.order_id}</h3>
                      </div>

                      <span
                        className={`order-status ${
                          (order.status || "").toLowerCase()
                        }`}
                      >
                        {order.status}
                      </span>
                    </div>

                    <div className="order-details">
                      <p>
                        <strong>Restaurant:</strong>{" "}
                        {order.restaurant || "Restaurant"}
                      </p>

                      <p>
                        <strong>Total Amount:</strong>{" "}
                        ₹{order.total_price}
                      </p>

                      <p>
                        <strong>Delivery Partner:</strong>{" "}
                        {order.delivery_partner?.name || "Not assigned"}
                      </p>

                      <p>
                        <strong>Tracking:</strong>{" "}
                        {order.tracking_mode || "SIMULATED"}
                      </p>
                    </div>

                    <button
                      className="primary-button"
                      onClick={() => trackOrder(order.order_id)}
                    >
                      📍 Track Order
                    </button>

                    {trackingOrder === order.order_id && trackingData && (
                      <div className="tracking-details">
                        <h3>📦 Delivery Tracking</h3>

                        <p>
                          <strong>Current Status:</strong>{" "}
                          {trackingData.status}
                        </p>

                        <p>
                          <strong>Delivery Partner:</strong>{" "}
                          {trackingData.delivery_partner?.name || "Not assigned"}
                        </p>

                        <p>
                          <strong>Phone:</strong>{" "}
                          {trackingData.delivery_partner?.phone || "Not available"}
                        </p>

                        <p>
                          <strong>Tracking Mode:</strong>{" "}
                          {trackingData.tracking_mode}
                        </p>

                        {trackingData.location && (
                          <p>
                            <strong>Location:</strong>{" "}
                            {trackingData.location.latitude},{" "}
                            {trackingData.location.longitude}
                          </p>
                        )}

                        <div className="tracking-progress">
                          {trackingData.all_statuses?.map(
                            (status, index) => {
                              const currentIndex =
                                trackingData.all_statuses.indexOf(
                                  trackingData.status
                                );

                              return (
                                <div
                                  key={status}
                                  className={
                                    index <= currentIndex
                                      ? "tracking-step completed"
                                      : "tracking-step"
                                  }
                                >
                                  <span>●</span>
                                  <small>
                                    {status.replaceAll("_", " ")}
                                  </small>
                                </div>
                              );
                            }
                          )}
                        </div>

                        <button
                          className="secondary-button"
                          onClick={() => {
                            setTrackingOrder(null);
                            setTrackingData(null);
                          }}
                        >
                          Close Tracking
                        </button>
                      </div>
                    )}
                  </article>
                ))}
              </div>
            )}
          </section>
        )}

        {/* AI ASSISTANT */}
        {page === "assistant" && (
          <section className="assistant-section">
            {messages.length === 0 ? (
              <div className="welcome">
                <div className="welcome-icon">👨‍🍳</div>

                <span className="eyebrow">
                  YOUR PERSONAL FOOD HELPER
                </span>

                <h1>
                  Hey {user?.name || "there"}! What are you craving today?
                </h1>

                <p>
                  Ask Twiggy Genie to find restaurants, suggest food
                  or help with your order.
                </p>

                <div className="suggestions">
                  <button
                    onClick={() => sendMessage("Find restaurants in Chennai")}
                  >
                    🍴 Find restaurants
                  </button>

                  <button
                    onClick={() => sendMessage("Show vegetarian food")}
                  >
                    🥗 Vegetarian food
                  </button>

                  <button
                    onClick={() => sendMessage("Show my cart")}
                  >
                    🛒 View my cart
                  </button>

                  <button
                    onClick={() => sendMessage("Track my order")}
                  >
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
                    {item.sender === "bot" ? "🤖 " : "👤 "}
                    {item.text}
                  </div>
                ))}

                {loading && (
                  <div className="message bot">
                    🤖 Twiggy Genie is thinking...
                  </div>
                )}
              </div>
            )}

            <form
              className="chat-input-area"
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

              <button disabled={loading || !message.trim()}>
                ➤
              </button>
            </form>
          </section>
        )}
      </main>

      {/* RIGHT CART PANEL */}
      <aside className="cart-panel">
        <h2>🛒 Your Cart</h2>

        <p className="cart-subtitle">
          {cart.items.length} item(s) in your cart
        </p>

        {cart.items.length === 0 ? (
          <div className="cart-empty">
            <span>🥡</span>
            <p>Your cart is empty.</p>
          </div>
        ) : (
          <>
            {cart.items.map((item) => (
              <div className="cart-item" key={item.dish_id}>
                <div className="food-icon">🍛</div>

                <div className="food-details">
                  <strong>{item.dish_name}</strong>
                  <small>
                    {item.quantity} × ₹{item.price}
                  </small>
                </div>
              </div>
            ))}

            <h3 className="cart-panel-total">
              Total: ₹{cart.total_price}
            </h3>

            <button
              className="checkout-button"
              onClick={() => setPage("cart")}
            >
              View Cart →
            </button>
          </>
        )}

        <div className="secure-note">
          🔒 Secure food ordering
        </div>
      </aside>
    </div>
  );
}

export default App;
