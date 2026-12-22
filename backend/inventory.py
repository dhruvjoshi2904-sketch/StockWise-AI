
from backend.db import get_connection


def get_all_products():
    query = """
        SELECT p.product_id, p.product_name, p.sku,
               c.category_name, p.selling_price, p.minimum_stock,
               COALESCE(SUM(b.quantity_on_hand), 0) AS stock_quantity
        FROM products p
        JOIN categories c ON p.category_id = c.category_id
        LEFT JOIN inventory_batches b ON p.product_id = b.product_id
        GROUP BY p.product_id, p.product_name, p.sku,
                 c.category_name, p.selling_price, p.minimum_stock
        ORDER BY p.product_name;
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            return cur.fetchall()


def get_expiry_alerts():
    query = """
        SELECT p.product_name, b.batch_code, b.quantity_on_hand,
               b.expiry_date,
               CASE WHEN b.expiry_date < CURRENT_DATE
                    THEN 'EXPIRED' ELSE 'EXPIRING SOON' END
        FROM inventory_batches b
        JOIN products p ON p.product_id = b.product_id
        WHERE b.quantity_on_hand > 0
          AND b.expiry_date <= CURRENT_DATE + 30
        ORDER BY b.expiry_date;
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            return cur.fetchall()


def get_movements():
    query = """
        SELECT m.movement_id, p.product_name, b.batch_code,
               m.movement_type, m.quantity, m.notes, m.created_at
        FROM stock_movements m
        JOIN inventory_batches b ON m.batch_id = b.batch_id
        JOIN products p ON b.product_id = p.product_id
        ORDER BY m.created_at DESC
        LIMIT 100;
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            return cur.fetchall()


def get_categories():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT category_id, category_name FROM categories ORDER BY category_name")
            return cur.fetchall()


def get_suppliers():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT supplier_id, supplier_name FROM suppliers ORDER BY supplier_name")
            return cur.fetchall()


def add_product(name, sku, category_id, price, minimum_stock):
    query = """
        INSERT INTO products
            (product_name, sku, category_id, selling_price, minimum_stock)
        VALUES (%s, %s, %s, %s, %s);
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, (name, sku, category_id, price, minimum_stock))




def receive_stock(product_id, supplier_id, batch_code, quantity, unit_cost, expiry_date):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO supplier_products
                    (supplier_id, product_id, purchase_price)
                VALUES (%s, %s, %s)
                ON CONFLICT (supplier_id, product_id)
                DO UPDATE SET purchase_price = EXCLUDED.purchase_price;
                """,
                (supplier_id, product_id, unit_cost),
            )

            cur.execute(
                """
                INSERT INTO inventory_batches
                    (product_id, supplier_id, batch_code,
                     expiry_date, quantity_on_hand, unit_cost)
                VALUES (%s, %s, %s, %s, 0, %s)
                RETURNING batch_id;
                """,
                (product_id, supplier_id, batch_code, expiry_date, unit_cost),
            )
            batch_id = cur.fetchone()[0]

            cur.execute(
                """
                INSERT INTO stock_movements
                    (batch_id, movement_type, quantity, notes)
                VALUES (%s, 'RECEIVE', %s, 'Stock received');
                """,
                (batch_id, quantity),
            )




def record_movement(batch_id, movement_type, quantity, notes=""):
    if movement_type not in ("SELL", "WASTE"):
        raise ValueError("Invalid movement type.")

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO stock_movements
                    (batch_id, movement_type, quantity, notes)
                VALUES (%s, %s, %s, %s);
                """,
                (batch_id, movement_type, quantity, notes),
            )


def get_batches():
    query = """
        SELECT b.batch_id, p.product_name, b.batch_code,
               b.quantity_on_hand, b.expiry_date
        FROM inventory_batches b
        JOIN products p ON p.product_id = b.product_id
        WHERE b.quantity_on_hand > 0
        ORDER BY b.expiry_date;
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            return cur.fetchall()


def get_dashboard_summary():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    COUNT(DISTINCT p.product_id),
                    COALESCE(SUM(b.quantity_on_hand), 0),
                    COUNT(DISTINCT CASE
                        WHEN COALESCE(stock.total, 0) <= p.minimum_stock
                        THEN p.product_id END),
                    COALESCE(SUM(b.quantity_on_hand * b.unit_cost), 0)
                FROM products p
                LEFT JOIN inventory_batches b ON b.product_id = p.product_id
                LEFT JOIN (
                    SELECT product_id, SUM(quantity_on_hand) AS total
                    FROM inventory_batches
                    GROUP BY product_id
                ) stock ON stock.product_id = p.product_id;
            """)
            return cur.fetchone()
