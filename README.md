# Integrated AI Assistant

An AI-powered assistant built with **FastAPI, ChromaDB, Groq, PostgreSQL and HTML/CSS/JavaScript**. It combines document-based question answering, CRM customer lookup, order management queries and email draft generation in one application.

## Features

- Upload PDF and DOCX documents.
- Extract and chunk document text.
- Generate embeddings and store them in ChromaDB.
- Ask questions and receive answers with document sources.
- Refuse questions unsupported by uploaded documents.
- Retrieve customer information through a Mock CRM API.
- Retrieve order status and customer order history from PostgreSQL.
- Maintain conversation history using session IDs.
- Generate formal or friendly email drafts.
- Simple web frontend with chat, document upload and email draft features.
- Validate API requests and handle errors.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API |
| ChromaDB | Vector database |
| Groq API | LLM responses and email generation |
| PyMuPDF | PDF extraction |
| python-docx | DOCX extraction |
| PostgreSQL | Order database |
| pg8000 | PostgreSQL connection |
| Pydantic | Data validation |
| HTML, CSS, JavaScript | Frontend |
| Pytest | Unit testing |

## Architecture

```mermaid
flowchart TD
    A[Web Frontend<br/>HTML CSS JavaScript] --> B[FastAPI Backend]

    B --> C[Document Upload and Parsing]
    C --> D[Chunking and Embeddings]
    D --> E[(ChromaDB)]
    B --> E

    B --> F[Groq LLM]
    B --> G[CRM Service]
    G --> H[Mock CRM API]

    B --> I[Order Service]
    I --> J[(PostgreSQL)]

    B --> K[Email Draft Service]
    K --> F
```

## Project Structure

```text
integrated-ai-assistant/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── models/
│   │   └── schemas.py
│   ├── routes/
│   │   ├── documents.py
│   │   └── chat.py
│   └── services/
│       ├── parser.py
│       ├── chunking.py
│       ├── embeddings.py
│       ├── ingestion.py
│       ├── retrieval.py
│       ├── crm.py
│       └── orders.py
├── mock_crm/
│   └── main.py
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
├── tests/
│   ├── test_crm.py
│   ├── test_orders.py
│   └── run_e2e.py
├── reports/
│   ├── e2e_results.csv
│   └── test_report.md
├── data/
├── uploads/
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/sivaprakashmyoho/integrated-ai-assistant.git
cd integrated-ai-assistant
```

### 2. Create and activate virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
pip install pytest httpx requests
```

### 4. Configure environment variables

Create a `.env` file in the project root.

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b

DB_HOST=localhost
DB_PORT=5432
DB_NAME=integrated_ai_db
DB_USER=assistant_reader
DB_PASSWORD=your_database_password
```

Use your own credentials locally. Never commit `.env` or expose credentials publicly.

### 5. Start PostgreSQL

Install and start PostgreSQL. Create the `integrated_ai_db` database, required tables and a read-only database user with the permissions described in the project setup.

### 6. Start the Mock CRM API

Open a separate PowerShell terminal:

```powershell
python -m uvicorn mock_crm.main:app --reload --port 8001
```

### 7. Start the FastAPI backend

Open another terminal in the project root:

```powershell
python -m uvicorn app.main:app --reload --reload-dir app
```

Backend URL:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### 8. Start the frontend

Open another terminal:

```powershell
python -m http.server 5500 --directory frontend
```

Open:

`http://127.0.0.1:5500`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application status |
| GET | `/health` | Health check |
| POST | `/documents` | Upload PDF or DOCX |
| GET | `/documents` | List uploaded documents |
| POST | `/chat` | Chat with documents, CRM and orders |
| POST | `/draft-email` | Generate an email draft |

## Example Questions

**Document Q&A**
- How many working hours must employees complete per day?
- Who must approve employee leave?
- What must employees maintain confidentiality about?

**Unanswerable questions**
- What is the company's annual bonus amount?
- How many casual leave days are allowed?

**CRM**
- Tell me the details and subscription plan of customer 3.
- What is the name and plan of customer 1?

**PostgreSQL orders**
- What is the status of order 1042?
- How many orders does customer 3 have?

**Email draft**
- Use the Draft Email button after a conversation.
- Choose Formal or Friendly tone.
- Review the generated subject and body.

Email drafts are returned to the frontend. The application does not send emails.

## Testing

Run mocked unit tests:

```powershell
python -m pytest tests -v
```

Run the 10-scenario end-to-end test:

```powershell
python tests/run_e2e.py
```

Test results are saved in:

- `reports/e2e_results.csv`
- `reports/test_report.md`

### Latest Test Results

| Test Type | Passed | Failed |
|---|---:|---:|
| End-to-end scenarios | 10 | 0 |
| Mocked unit tests | 6 | 0 |

See `reports/test_report.md` for the detailed report.

## Security

- Environment variables are stored in `.env`.
- `.env` is excluded through `.gitignore`.
- PostgreSQL uses a read-only application role.
- SQL queries use parameterized values.
- Customer and order information is retrieved through dedicated tools.

## Limitations

- Conversation history is maintained in application memory and is lost when the backend restarts.
- CRM data is currently provided by a mock API.
- The application requires a valid Groq API key.
- Email functionality generates drafts only; it does not send messages.

## Author

**Sivaprakash M.**

Master's in Computer Science

GitHub: https://github.com/sivaprakashmyoho