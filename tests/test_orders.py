
from unittest.mock import Mock, patch

from app.services.orders import get_order_status, get_customer_orders


@patch("app.services.orders.get_db_connection")
def test_get_order_status_success(mock_connection):
    mock_conn = Mock()
    mock_cursor = Mock()

    mock_connection.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor

    mock_cursor.fetchone.return_value = (
        1042, 3, "Out for delivery",
        "2026-03-12", None, 3200
    )

    result = get_order_status(1042)

    assert result["order_id"] == 1042
    assert result["status"] == "Out for delivery"
    assert result["total_amount"] == 3200.0
    mock_conn.close.assert_called_once()


@patch("app.services.orders.get_db_connection")
def test_get_order_status_not_found(mock_connection):
    mock_conn = Mock()
    mock_cursor = Mock()

    mock_connection.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor
    mock_cursor.fetchone.return_value = None

    result = get_order_status(9999)

    assert result == {"error": "Order 9999 was not found."}
    mock_conn.close.assert_called_once()


@patch("app.services.orders.get_db_connection")
def test_get_customer_orders_success(mock_connection):
    mock_conn = Mock()
    mock_cursor = Mock()

    mock_connection.return_value = mock_conn
    mock_conn.cursor.return_value = mock_cursor

    mock_cursor.fetchall.return_value = [
        (1042, "2026-03-10", "Out for delivery",
         "2026-03-12", None, 3200)
    ]

    result = get_customer_orders(3)

    assert result["customer_id"] == 3
    assert result["total_orders"] == 1
    assert result["orders"][0]["order_id"] == 1042
    mock_conn.close.assert_called_once()
