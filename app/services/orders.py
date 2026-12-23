import os
import pg8000.dbapi as pg8000
from dotenv import load_dotenv

load_dotenv(override=True)


def get_db_connection():
    return pg8000.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", 5432)),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )


def get_order_status(order_id: int):
    conn = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT order_id, customer_id, status,
                   shipped_date, delivery_date, total_amount
            FROM orders
            WHERE order_id = %s
            """,
            (order_id,)
        )

        row = cursor.fetchone()

        if row is None:
            return {"error": f"Order {order_id} was not found."}

        return {
            "order_id": row[0],
            "customer_id": row[1],
            "status": row[2],
            "shipped_date": str(row[3]) if row[3] else None,
            "delivery_date": str(row[4]) if row[4] else None,
            "total_amount": float(row[5])
        }

    except pg8000.Error:
        return {"error": "Order database is currently unavailable."}

    finally:
        if conn:
            conn.close()


def get_customer_orders(customer_id: int):
    conn = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT order_id, order_date, status,
                   shipped_date, delivery_date, total_amount
            FROM orders
            WHERE customer_id = %s
            ORDER BY order_date DESC
            """,
            (customer_id,)
        )

        rows = cursor.fetchall()

        return {
            "customer_id": customer_id,
            "total_orders": len(rows),
            "orders": [
                {
                    "order_id": row[0],
                    "order_date": str(row[1]),
                    "status": row[2],
                    "shipped_date": str(row[3]) if row[3] else None,
                    "delivery_date": str(row[4]) if row[4] else None,
                    "total_amount": float(row[5])
                }
                for row in rows
            ]
        }

    except pg8000.Error:
        return {"error": "Order database is currently unavailable."}

    finally:
        if conn:
            conn.close()