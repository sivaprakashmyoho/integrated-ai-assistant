
import csv
import time
import uuid
from pathlib import Path

import requests


API_URL = "http://127.0.0.1:8000"

results = []
order_session_id = None


def record_result(name, category, tools_used, passed, elapsed, details):
    results.append({
        "scenario": name,
        "category": category,
        "result": "PASS" if passed else "FAIL",
        "response_time_seconds": round(elapsed, 2),
        "tools_used": tools_used,
        "details": details
    })

    status = "PASS" if passed else "FAIL"
    print(f"{status} | {name} | {elapsed:.2f}s | {details}")


def run_chat_scenario(name, category, message, expected, tools_used,
                      require_source=False):
    global order_session_id

    session_id = f"e2e-{uuid.uuid4()}"

    start = time.perf_counter()

    try:
        response = requests.post(
            f"{API_URL}/chat",
            json={
                "message": message,
                "session_id": session_id
            },
            timeout=90
        )

        elapsed = time.perf_counter() - start
        response.raise_for_status()

        data = response.json()
        answer = data.get("answer", "")
        sources = data.get("sources", [])

        passed = expected.lower() in answer.lower()

        if require_source:
            passed = passed and len(sources) > 0

        if name == "Order status":
            order_session_id = session_id

        record_result(
            name,
            category,
            tools_used,
            passed,
            elapsed,
            answer.replace("\n", " ")[:180]
        )

    except Exception as error:
        elapsed = time.perf_counter() - start

        record_result(
            name,
            category,
            tools_used,
            False,
            elapsed,
            str(error)
        )


def run_email_scenario():
    name = "Email draft"
    start = time.perf_counter()

    try:
        if not order_session_id:
            raise RuntimeError("Order scenario session is missing.")

        response = requests.post(
            f"{API_URL}/draft-email",
            json={
                "session_id": order_session_id,
                "tone": "formal"
            },
            timeout=90
        )

        elapsed = time.perf_counter() - start
        response.raise_for_status()

        data = response.json()

        passed = (
            bool(data.get("subject", "").strip())
            and bool(data.get("body", "").strip())
        )

        record_result(
            name,
            "Email",
            "Groq LLM (draft-email)",
            passed,
            elapsed,
            f"Subject: {data.get('subject', '')}"
        )

    except Exception as error:
        elapsed = time.perf_counter() - start

        record_result(
            name,
            "Email",
            "Groq LLM (draft-email)",
            False,
            elapsed,
            str(error)
        )


def main():
    print("\nINTEGRATED AI ASSISTANT - E2E TESTING")
    print("=" * 65)

    # 1-3: Document questions
    run_chat_scenario(
        "Working hours",
        "Document Q&A",
        "How many working hours must employees complete per day?",
        "eight working hours",
        "search_chunks (RAG)",
        True
    )

    run_chat_scenario(
        "Leave approval",
        "Document Q&A",
        "Who must approve an employee's leave?",
        "supervisor",
        "search_chunks (RAG)",
        True
    )

    run_chat_scenario(
        "Confidentiality",
        "Document Q&A",
        "What must employees maintain confidentiality about?",
        "company information",
        "search_chunks (RAG)",
        True
    )

    # 4-5: Unanswerable questions
    run_chat_scenario(
        "Annual bonus refusal",
        "Unanswerable",
        "What is the company's annual bonus amount?",
        "I don't know based on the uploaded documents.",
        "search_chunks (RAG)"
    )

    run_chat_scenario(
        "Casual leave refusal",
        "Unanswerable",
        "How many casual leave days are allowed?",
        "I don't know based on the uploaded documents.",
        "search_chunks (RAG)"
    )

    # 6-7: CRM questions
    run_chat_scenario(
        "Customer 3 details",
        "CRM",
        "Tell me the details and subscription plan of customer 3.",
        "Rahul",
        "get_customer_details"
    )

    run_chat_scenario(
        "Customer 1 details",
        "CRM",
        "What is the name and plan of customer 1?",
        "Arun",
        "get_customer_details"
    )

    # 8-9: Order questions
    run_chat_scenario(
        "Order status",
        "Orders",
        "What is the status of order 1042?",
        "Out for delivery",
        "get_order_status"
    )

    run_chat_scenario(
        "Customer order history",
        "Orders",
        "How many orders does customer 3 have?",
        "4",
        "get_customer_orders"
    )

    # 10: Email draft
    run_email_scenario()

    # Save CSV report
    report_path = Path(__file__).resolve().parent.parent / "reports"
    report_path.mkdir(exist_ok=True)

    csv_path = report_path / "e2e_results.csv"

    with open(csv_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "scenario",
                "category",
                "result",
                "response_time_seconds",
                "tools_used",
                "details"
            ]
        )

        writer.writeheader()
        writer.writerows(results)

    passed = sum(item["result"] == "PASS" for item in results)
    failed = len(results) - passed

    print("\n" + "=" * 65)
    print(f"TOTAL SCENARIOS: {len(results)}")
    print(f"PASSED: {passed}")
    print(f"FAILED: {failed}")
    print(f"CSV REPORT: {csv_path}")
    print("=" * 65)


if __name__ == "__main__":
    main()
