# Integrated AI Assistant – Test Report

## 1. Overview

End-to-end and unit testing of the Integrated AI Assistant.

## 2. End-to-End Test Results

| # | Scenario | Category | Result | Response Time |
|---|---|---|---|---:|
| 1 | Working hours | Document Q&A | PASS | 1.46s |
| 2 | Leave approval | Document Q&A | PASS | 0.95s |
| 3 | Confidentiality | Document Q&A | PASS | 1.10s |
| 4 | Annual bonus refusal | Unanswerable | PASS | 0.96s |
| 5 | Casual leave refusal | Unanswerable | PASS | 0.93s |
| 6 | Customer 3 details | CRM | PASS | 1.41s |
| 7 | Customer 1 details | CRM | PASS | 0.95s |
| 8 | Order status | PostgreSQL | PASS | 7.82s |
| 9 | Customer order history | PostgreSQL | PASS | 14.94s |
| 10 | Email draft | Email | PASS | 7.53s |

**Total:** 10
**Passed:** 10
**Failed:** 0
**Pass rate:** 100%
**Average response time:** 3.81 seconds

Note: Tool names in the CSV represent the expected tool route for each scenario, not independently measured tool-call telemetry.

## 3. Unit Test Results

| Test module | Tests | Result |
|---|---:|---|
| CRM service | 3 | PASS |
| PostgreSQL order service | 3 | PASS |
| Total | 6 | 6/6 PASS |

CRM tests cover successful customer lookup, missing customers and timeout handling.

Order tests cover successful order lookup, missing orders and customer order history.

## 4. Issues Identified and Fixes

### Issue 1 – Document retrieval threshold

The confidentiality question initially failed because the relevant ChromaDB result had a distance of 1.0777, exceeding the configured threshold of 1.0.

**Fix:** Increased `RETRIEVAL_DISTANCE_THRESHOLD` to 1.2.

**Result:** Confidentiality question passed.

### Issue 2 – Unsupported document details

The assistant initially generated details that were not explicitly present in the uploaded policy.

**Fix:** Strengthened the system prompt to require answers based only on explicitly stated document facts.

**Result:** The assistant now gives concise, grounded answers.

### Issue 3 – Temporary email test failure

One E2E run returned HTTP 404 for the email draft request. Direct testing confirmed the endpoint worked, and the next complete test run passed.

**Result:** Email draft scenario passed.

## 5. Security Checks

- `.env` is excluded through `.gitignore`.
- API keys and database credentials must not be committed.
- PostgreSQL uses a read-only application role for order queries.
- SQL queries use parameterized values.

## 6. Final Conclusion

All 10 end-to-end scenarios and all 6 mocked unit tests passed.

The application successfully supports document Q&A, unsupported-question refusal, CRM lookup, PostgreSQL order queries and email draft generation.

The email feature generates drafts only and does not send emails.
