from backend.db import get_connection


def _require_positive_integer(value, field_name):
    """Reject booleans, non-integers, zero, and negative values."""
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"{field_name} must be a positive whole number.")


def _validate_movement_input(batch_id, movement_type, quantity):
    _require_positive_integer(batch_id, "Batch ID")
    _require_positive_integer(quantity, "Quantity")

    if movement_type not in ("SELL", "WASTE"):
        raise ValueError("Movement type must be SELL or WASTE.")


def _validate_receive_input(product_id, supplier_id, batch_code, quantity, unit_cost):
    _require_positive_integer(product_id, "Product ID")
    _require_positive_integer(supplier_id, "Supplier ID")
    _require_positive_integer(quantity, "Quantity")

    if not isinstance(batch_code, str) or not batch_code.strip():
        raise ValueError("Batch code cannot be empty.")

    try:
        cost = float(unit_cost)
    except (TypeError, ValueError):
        raise ValueError("Unit cost must be a valid non-negative number.") from None

    if cost < 0:
        raise ValueError("Unit cost cannot be negative.")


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
            cur.execute(
                "SELECT category_id, category_name FROM categories ORDER BY category_name"
            )
            return cur.fetchall()


def get_suppliers():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT supplier_id, supplier_name FROM suppliers ORDER BY supplier_name"
            )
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
    """
    Record a received batch and its RECEIVE movement in one transaction.

    The database trigger increases quantity_on_hand. If any statement fails,
    the connection context rolls the whole transaction back.
    """
    _validate_receive_input(product_id, supplier_id, batch_code, quantity, unit_cost)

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
                (product_id, supplier_id, batch_code.strip(), expiry_date, unit_cost),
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
    """
    Record a sale or waste movement after checking the batch balance.

    SELECT ... FOR UPDATE locks the batch row while its available quantity is
    checked. The trigger remains the final database-level safeguard, so a
    concurrent transaction cannot reduce stock below zero.
    """
    _validate_movement_input(batch_id, movement_type, quantity)

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT quantity_on_hand
                FROM inventory_batches
                WHERE batch_id = %s
                FOR UPDATE;
                """,
                (batch_id,),
            )
            batch = cur.fetchone()

            if batch is None:
                raise ValueError("The selected inventory batch does not exist.")

            available_quantity = batch[0]
            if quantity > available_quantity:
                raise ValueError(
                    f"Insufficient stock. Available: {available_quantity}; "
                    f"requested: {quantity}."
                )

            cur.execute(
                """
                INSERT INTO stock_movements
                    (batch_id, movement_type, quantity, notes)
                VALUES (%s, %s, %s, %s);
                """,
                (batch_id, movement_type, quantity, notes.strip() if notes else ""),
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
    # Aggregate batches before joining to products to avoid multiplying values.
    query = """
        WITH product_stock AS (
            SELECT
                product_id,
                SUM(quantity_on_hand) AS total_quantity,
                SUM(quantity_on_hand * unit_cost) AS total_cost_value
            FROM inventory_batches
            GROUP BY product_id
        )
        SELECT
            COUNT(p.product_id),
            COALESCE(SUM(ps.total_quantity), 0),
            COUNT(*) FILTER (
                WHERE COALESCE(ps.total_quantity, 0) <= p.minimum_stock
            ),
            COALESCE(SUM(ps.total_cost_value), 0)
        FROM products p
        LEFT JOIN product_stock ps ON ps.product_id = p.product_id;
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            return cur.fetchone()
