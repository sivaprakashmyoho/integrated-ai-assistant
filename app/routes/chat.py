
import json

from fastapi import APIRouter, HTTPException
from groq import AsyncGroq

from app.config import (
    GROQ_API_KEY,
    GROQ_MODEL,
    TOP_K,
    RETRIEVAL_DISTANCE_THRESHOLD
)
from app.models.schemas import (
    ChatRequest,
    ChatResponse,
    SourceInfo,
    DraftEmailRequest,
    DraftEmailResponse
)
from app.services.retrieval import search_chunks
from app.services.crm import get_customer_details
from app.services.orders import get_order_status, get_customer_orders


router = APIRouter()

client = AsyncGroq(api_key=GROQ_API_KEY)

session_history = {}
MAX_HISTORY = 5


# Tool definitions for Groq
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_customer_details",
            "description": "Get customer details from the CRM using customer ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "integer",
                        "description": "The customer ID"
                    }
                },
                "required": ["customer_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_order_status",
            "description": "Get the status and delivery details of an order using its order ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "integer",
                        "description": "The order ID"
                    }
                },
                "required": ["order_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_customer_orders",
            "description": "Get all orders belonging to a customer using their customer ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "integer",
                        "description": "The customer ID"
                    }
                },
                "required": ["customer_id"]
            }
        }
    }
]


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):

    if not GROQ_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="Groq API key is not configured."
        )

    message = request.message.strip()
    session_id = request.session_id.strip()

    if not message or not session_id:
        raise HTTPException(
            status_code=422,
            detail="Message and session ID cannot be empty."
        )

    history = session_history.get(session_id, [])

    # Retrieve relevant document chunks
    previous_user_messages = [
        item["content"]
        for item in history
        if item["role"] == "user"
    ]

    retrieval_query = " ".join(previous_user_messages + [message])

    retrieved_chunks = search_chunks(
        query=retrieval_query,
        top_k=TOP_K
    )

    retrieved_chunks = [
        chunk for chunk in retrieved_chunks
        if chunk["distance"] <= RETRIEVAL_DISTANCE_THRESHOLD
    ]

    # Build document context and sources
    context_parts = []
    sources = []

    for chunk in retrieved_chunks:
        page = chunk["page"]

        context_parts.append(
            f"Source: {chunk['filename']}, Page: {page}\n"
            f"Content: {chunk['text']}"
        )

        source = SourceInfo(
            filename=chunk["filename"],
            page=page if page > 0 else None
        )

        if source not in sources:
            sources.append(source)

    context = "\n\n".join(context_parts)

    if not context:
        context = "No relevant uploaded document content was found."

    # System prompt
    system_prompt = f"""
    You are an Integrated AI Assistant with document search, CRM, and PostgreSQL order database tools.

    IMPORTANT TOOL ROUTING RULES:

    1. For ANY question about a customer, customer ID, customer name, email, city, or subscription plan, ALWAYS call get_customer_details.
    2. Do not answer customer questions using document context.
    3. If the CRM tool returns an error, clearly explain that the customer was not found or the CRM service is unavailable.
    4. Never invent customer information.

    5. For questions about a specific order ID, order status, shipping, or delivery, ALWAYS call get_order_status.
    6. For questions about a customer's order history, ALWAYS call get_customer_orders.
    7. Never invent order information. Always use database tool results.
    8. Never generate or execute SQL yourself.

    9. For questions specifically about uploaded documents, use only the document context.
    10. Answer strictly using facts explicitly stated in the document.
    11. Do not add examples, explanations, assumptions, or outside knowledge.
    12. Do not expand short policy statements with related information.
    13. If the answer is unavailable in the document context, say:
        "I don't know based on the uploaded documents."
    14. Keep document answers concise and faithful to the source.

    DOCUMENT CONTEXT:
    {context}
    """


    messages = [
        {"role": "system", "content": system_prompt},
        *history,
        {"role": "user", "content": message}
    ]

    try:
        # Allow the LLM to decide whether to call tools
        for _ in range(3):

            response = await client.chat.completions.create(
                model=GROQ_MODEL,
                messages=messages,
                tools=tools,
                tool_choice="auto",
                temperature=0
            )

            assistant_message = response.choices[0].message

            if not assistant_message.tool_calls:
                answer = assistant_message.content or (
                    "I don't know based on the uploaded documents."
                )
                break

            messages.append(
                assistant_message.model_dump(exclude_none=True)
            )

            for tool_call in assistant_message.tool_calls:

                function_name = tool_call.function.name
                arguments = json.loads(tool_call.function.arguments)

                if function_name == "get_customer_details":
                    result = get_customer_details(
                        arguments["customer_id"]
                    )

                elif function_name == "get_order_status":
                    result = get_order_status(
                        arguments["order_id"]
                    )

                elif function_name == "get_customer_orders":
                    result = get_customer_orders(
                        arguments["customer_id"]
                    )

                else:
                    result = {"error": "Unknown tool requested."}

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(result)
                })

        else:
            answer = "Unable to complete the requested tool operation."

        # Save conversation history
        history.append({
            "role": "user",
            "content": message
        })

        history.append({
            "role": "assistant",
            "content": answer
        })

        session_history[session_id] = history[-MAX_HISTORY:]

        return ChatResponse(
            answer=answer,
            sources=sources,
            session_id=session_id
        )

    except Exception as error:
        print("Chat error:", str(error))

        raise HTTPException(
            status_code=502,
            detail="Unable to generate an answer using Groq."
        ) from error


@router.post("/draft-email", response_model=DraftEmailResponse)
async def draft_email(request: DraftEmailRequest):

    # Get conversation history
    history = session_history.get(request.session_id, [])

    if not history:
        raise HTTPException(
            status_code=404,
            detail="No conversation history found for this session."
        )

    # Convert conversation history into text
    conversation = "\n".join(
        f"{item['role']}: {item['content']}"
        for item in history
    )

    # Generate email based on conversation
    prompt = f"""
    Create a polite summary email based on the conversation below.

    Tone: {request.tone}

    Requirements:
    1. Generate a clear and relevant email subject.
    2. Write a polite email body.
    3. Include the recipient's name if available.
    4. Summarise the important key points.
    5. Include next steps if applicable.
    6. Do not invent missing information.
    7. Do not send the email. Only create a draft.

    Conversation:
    {conversation}
    """

    try:
        response = await client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a professional email writing assistant. "
                        "Return only valid JSON with two fields: "
                        "subject and body. Do not include Markdown."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            response_format={"type": "json_object"},
            temperature=0.3
        )

        result = json.loads(
            response.choices[0].message.content
        )

        return DraftEmailResponse(
            subject=result["subject"],
            body=result["body"]
        )

    except Exception as error:
        print("Email draft error:", str(error))

        raise HTTPException(
            status_code=502,
            detail="Unable to generate email draft."
        ) from error
