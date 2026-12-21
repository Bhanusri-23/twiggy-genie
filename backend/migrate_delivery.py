
from sqlalchemy import inspect, text
from app.database import engine

columns = {
    "delivery_boy_name": "VARCHAR(100)",
    "delivery_boy_phone": "VARCHAR(20)",
    "delivery_latitude": "FLOAT",
    "delivery_longitude": "FLOAT",
    "tracking_mode": "VARCHAR(20) DEFAULT 'SIMULATED'"
}

inspector = inspect(engine)

if "orders" not in inspector.get_table_names():
    print("Orders table not found!")
else:
    existing = {
        column["name"]
        for column in inspector.get_columns("orders")
    }

    with engine.begin() as connection:
        for name, data_type in columns.items():
            if name not in existing:
                connection.execute(
                    text(
                        f"ALTER TABLE orders ADD COLUMN {name} {data_type}"
                    )
                )
                print(f"Added column: {name}")

    print("Delivery migration completed!")
