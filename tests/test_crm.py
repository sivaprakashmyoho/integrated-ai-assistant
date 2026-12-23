
import requests
from unittest.mock import Mock, patch

from app.services.crm import get_customer_details


@patch("app.services.crm.session.get")
def test_get_customer_details_success(mock_get):
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "id": 3,
        "name": "Rahul",
        "plan": "Standard"
    }
    mock_get.return_value = mock_response

    result = get_customer_details(3)

    assert result["name"] == "Rahul"
    assert result["plan"] == "Standard"


@patch("app.services.crm.session.get")
def test_get_customer_details_not_found(mock_get):
    mock_response = Mock()
    mock_response.status_code = 404
    mock_get.return_value = mock_response

    result = get_customer_details(99)

    assert result == {"error": "Customer 99 was not found."}


@patch("app.services.crm.session.get")
def test_get_customer_details_timeout(mock_get):
    mock_get.side_effect = requests.Timeout()

    result = get_customer_details(3)

    assert result == {
        "error": "CRM service timed out. Please try again."
    }
