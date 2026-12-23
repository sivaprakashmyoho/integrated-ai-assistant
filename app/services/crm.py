
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


CRM_BASE_URL = "http://127.0.0.1:8001"


# Create a retry-enabled HTTP session
session = requests.Session()

retry_strategy = Retry(
    total=3,
    backoff_factor=0.5,
    status_forcelist=[500, 502, 503, 504],
    allowed_methods=["GET"]
)

adapter = HTTPAdapter(max_retries=retry_strategy)
session.mount("http://", adapter)
session.mount("https://", adapter)


def get_customer_details(customer_id: int):
    """Fetch customer details from the mock CRM API."""

    try:
        response = session.get(
            f"{CRM_BASE_URL}/customers/{customer_id}",
            timeout=5
        )

        if response.status_code == 404:
            return {
                "error": f"Customer {customer_id} was not found."
            }

        response.raise_for_status()

        return response.json()

    except requests.Timeout:
        return {"error": "CRM service timed out. Please try again."}

    except requests.RequestException:
        return {"error": "CRM service is currently unavailable."}
