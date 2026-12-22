# Integrated AI Assistant

A document-based AI assistant built using **FastAPI, ChromaDB, and Groq**. It allows users to upload PDF and Word documents, ask questions about their content, and receive AI-generated answers with source references.

## Features

- Upload PDF and DOCX documents.
- Extract text using PyMuPDF and python-docx.
- Split document content into overlapping chunks.
- Generate embeddings using ChromaDB's default embedding function.
- Store and retrieve document chunks using ChromaDB.
- Generate context-based answers using the Groq API.
- Display source filenames and page numbers.
- Maintain conversation history using session IDs.
- Support contextual follow-up questions.
- Reject unsupported file formats with HTTP 415.
- Validate API requests using Pydantic.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API development |
| ChromaDB | Vector database |
| Groq API | LLM-powered responses |
| PyMuPDF | PDF text extraction |
| python-docx | Word document extraction |
| Pydantic | Request and response validation |

## Project Structure

```text
integrated-ai-assistant/
│
├── app/
│   ├── main.py
│   ├── config.py
│   │
│   ├── models/
│   │   └── schemas.py
│   │
│   ├── routes/
│   │   ├── documents.py
│   │   └── chat.py
│   │
│   └── services/
│       ├── parser.py
│       ├── chunking.py
│       ├── embeddings.py
│       ├── ingestion.py
│       └── retrieval.py
│
├── data/
├── uploads/
├── outputs/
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

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-20b
```

Never commit your actual API key to GitHub.

### 6. Run the application

```bash
python -m uvicorn app.main:app --reload --reload-dir app
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application status |
| GET | `/health` | Health check |
| POST | `/documents` | Upload PDF or DOCX |
| GET | `/documents` | List uploaded documents |
| POST | `/chat` | Ask questions about uploaded documents |

## API Usage

### Upload a document

**POST** `/documents`

Upload a PDF or DOCX document using the `file` form field.

### List documents

**GET** `/documents`

Returns uploaded document information, including document IDs and chunk counts.

### Chat with documents

**POST** `/chat`

Example request:

```json
{
  "message": "How many working hours must employees complete per day?",
  "session_id": "session-001"
}
```

Example response:

```json
{
  "answer": "Employees must complete eight working hours per day.",
  "sources": [
    {
      "filename": "employee_policy.pdf",
      "page": 1
    }
  ],
  "session_id": "session-001"
}
```

## Testing

The following functionality has been manually tested through FastAPI Swagger UI:

- PDF document upload and text extraction.
- DOCX document upload and text extraction.
- Document listing.
- Relevant question answering.
- Contextual follow-up questions.
- Source reference generation.
- Unknown-answer handling.
- Unsupported file rejection (HTTP 415).
- Empty message and session ID validation (HTTP 422).

Open the interactive API documentation at:

`http://127.0.0.1:8000/docs`

## Configuration

The application uses configurable chunking and retrieval settings, including chunk size, overlap, top-k retrieval, and a provisional retrieval-distance threshold.

Conversation history is maintained in application memory and is not persistent across server restarts.

## Future Improvements

- Server-Sent Events (SSE) for streaming responses.
- Persistent conversation history.
- Improved retrieval evaluation and relevance filtering.
- Automated API testing.

## Author

**Sivaprakash M.**

Master's in Computer Science

GitHub: https://github.com/sivaprakashmyoho