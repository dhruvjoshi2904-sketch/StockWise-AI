
from datetime import date, timedelta

from backend.db import get_connection


CATEGORIES = [
    ("Dairy", "Milk and dairy products"),
    ("Fruits", "Fresh fruits"),
    ("Vegetables", "Fresh vegetables"),
    ("Beverages", "Drinks and beverages"),
    ("Bakery", "Bread and bakery products"),
    ("Snacks", "Packaged snacks"),
    ("Frozen Foods", "Frozen products"),
    ("Grains & Staples", "Rice, pasta and flour"),
]

SUPPLIERS = [
    ("Fresh Foods Ltd", "fresh@example.com", "123456789"),
    ("Green Valley Supplies", "green@example.com", "123456790"),
    ("Daily Needs GmbH", "daily@example.com", "123456791"),
    ("Euro Wholesale", "euro@example.com", "123456792"),
    ("Food Basket Ltd", "basket@example.com", "123456793"),
]

# name, category, SKU, selling price, minimum stock, purchase cost, expiry days
PRODUCTS = [
    ("Whole Milk 1L", "Dairy", "MILK002", 2.50, 10, 1.50, 20),
    ("Cheddar Cheese", "Dairy", "DAIRY001", 4.50, 8, 2.80, 60),
    ("Butter 250g", "Dairy", "DAIRY002", 2.20, 8, 1.30, 45),
    ("Greek Yogurt", "Dairy", "DAIRY003", 1.80, 10, 1.00, 25),

    ("Red Apples 1kg", "Fruits", "FRUIT001", 2.99, 10, 1.60, 15),
    ("Bananas 1kg", "Fruits", "FRUIT002", 1.99, 10, 1.10, 7),
    ("Oranges 1kg", "Fruits", "FRUIT003", 2.49, 8, 1.30, 20),
    ("Grapes 500g", "Fruits", "FRUIT004", 3.49, 6, 2.00, 10),

    ("Potatoes 2kg", "Vegetables", "VEG001", 3.49, 10, 2.00, 45),
    ("Tomatoes 1kg", "Vegetables", "VEG002", 2.49, 10, 1.40, 8),
    ("Onions 1kg", "Vegetables", "VEG003", 1.79, 8, 0.90, 30),
    ("Carrots 1kg", "Vegetables", "VEG004", 1.99, 8, 1.00, 25),
    ("Cucumber", "Vegetables", "VEG005", 1.49, 6, 0.70, 10),

    ("Mineral Water 1.5L", "Beverages", "DRINK001", 0.89, 20, 0.35, 365),
    ("Orange Juice 1L", "Beverages", "DRINK002", 2.49, 10, 1.30, 120),
    ("Cola 1.5L", "Beverages", "DRINK003", 1.99, 10, 0.90, 180),

    ("White Bread", "Bakery", "BAKE001", 2.29, 10, 1.10, 4),
    ("Croissants 4 Pack", "Bakery", "BAKE002", 3.49, 6, 1.80, 6),
    ("Chocolate Cake", "Bakery", "BAKE003", 8.99, 4, 5.00, 5),

    ("Potato Chips", "Snacks", "SNACK001", 1.79, 12, 0.80, 180),
    ("Chocolate Bar", "Snacks", "SNACK002", 1.29, 15, 0.55, 240),
    ("Butter Biscuits", "Snacks", "SNACK003", 2.49, 8, 1.20, 180),

    ("Frozen Pizza", "Frozen Foods", "FROZEN001", 4.99, 8, 2.80, 180),
    ("Frozen Peas 1kg", "Frozen Foods", "FROZEN002", 2.99, 8, 1.50, 240),
    ("Ice Cream 500ml", "Frozen Foods", "FROZEN003", 3.49, 6, 1.90, 150),

    ("Basmati Rice 1kg", "Grains & Staples", "GRAIN001", 3.49, 10, 1.80, 365),
    ("Pasta 500g", "Grains & Staples", "GRAIN002", 1.49, 12, 0.65, 365),
    ("Wheat Flour 1kg", "Grains & Staples", "GRAIN003", 1.79, 10, 0.80, 365),
    ("Breakfast Cereal", "Grains & Staples", "GRAIN004", 3.99, 8, 2.10, 240),
]


def seed_database():
    with get_connection() as conn:
        with conn.cursor() as cur:

            # 1. Insert categories if they do not already exist
            for name, description in CATEGORIES:
                cur.execute(
                    """
                    INSERT INTO categories (category_name, description)
                    SELECT %s, %s
                    WHERE NOT EXISTS (
                        SELECT 1 FROM categories
                        WHERE category_name = %s
                    );
                    """,
                    (name, description, name),
                )

            # 2. Insert suppliers if they do not already exist
            for name, email, phone in SUPPLIERS:
                cur.execute(
                    """
                    INSERT INTO suppliers (supplier_name, email, phone)
                    SELECT %s, %s, %s
                    WHERE NOT EXISTS (
                        SELECT 1 FROM suppliers
                        WHERE supplier_name = %s
                    );
                    """,
                    (name, email, phone, name),
                )

            # 3. Get supplier IDs
            cur.execute(
                "SELECT supplier_id FROM suppliers ORDER BY supplier_id"
            )
            supplier_ids = [row[0] for row in cur.fetchall()]

            if not supplier_ids:
                raise RuntimeError("No suppliers found.")

            # 4. Insert products, supplier relationships and batches
            for index, item in enumerate(PRODUCTS):

                name, category, sku, price, minimum, cost, expiry_days = item

                cur.execute(
                    """
                    SELECT category_id
                    FROM categories
                    WHERE category_name = %s;
                    """,
                    (category,),
                )
                category_row = cur.fetchone()

                if category_row is None:
                    raise RuntimeError(f"Category not found: {category}")

                category_id = category_row[0]

                # Create product only if SKU does not exist
                cur.execute(
                    """
                    INSERT INTO products
                        (category_id, product_name, sku,
                         selling_price, minimum_stock)
                    SELECT %s, %s, %s, %s, %s
                    WHERE NOT EXISTS (
                        SELECT 1 FROM products WHERE sku = %s
                    );
                    """,
                    (category_id, name, sku, price, minimum, sku),
                )

                cur.execute(
                    "SELECT product_id FROM products WHERE sku = %s;",
                    (sku,),
                )
                product_row = cur.fetchone()

                if product_row is None:
                    raise RuntimeError(f"Product could not be created: {sku}")

                product_id = product_row[0]

                supplier_id = supplier_ids[index % len(supplier_ids)]

                # IMPORTANT: create supplier-product relationship first
                cur.execute(
                    """
                    INSERT INTO supplier_products
                        (supplier_id, product_id, purchase_price)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (supplier_id, product_id) DO NOTHING;
                    """,
                    (supplier_id, product_id, cost),
                )

                # Create batch only if batch code does not exist
                batch_code = f"{sku}-B001"

                cur.execute(
                    """
                    INSERT INTO inventory_batches
                        (product_id, supplier_id, batch_code,
                         expiry_date, quantity_on_hand, unit_cost)
                    SELECT %s, %s, %s, %s, %s, %s
                    WHERE NOT EXISTS (
                        SELECT 1 FROM inventory_batches
                        WHERE batch_code = %s
                    );
                    """,
                    (
                        product_id,
                        supplier_id,
                        batch_code,
                        date.today() + timedelta(days=expiry_days),
                        5 if index % 7 == 0 else 25 + (index % 5) * 10,
                        cost,
                        batch_code,
                    ),
                )

    print("Demo inventory successfully populated!")


if __name__ == "__main__":
    try:
        seed_database()
        print("StockWise-AI sample database is ready!")
    except Exception as error:
        print("Database seeding failed:", error)
        raise
