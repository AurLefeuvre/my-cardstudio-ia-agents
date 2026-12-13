"""Main API for the ADK Conversational Image Agent"""

import json
import logging
import sys
import time
import uuid
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Any, Optional

import google.cloud.logging
from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from google.genai.errors import ServerError
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from app.acl.acl_user_auth import validate_user_email
from app.agents.router_agent import create_router_agent
from app.auth import verify_token
from app.callbacks.card_modification_callback import process_card_modification
from app.monitoring.telemetry import get_trace_id, setup_telemetry, trace_agent
from app.schemas.api_schemas import ChatRequest, ChatResponse, Message
from app.settings import settings
from app.utils import format_conversation_for_agent, get_card_metadata

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)

logger = logging.getLogger(__name__)

if settings.is_prod:
    try:
        logging_client = google.cloud.logging.Client()
        logging_client.setup_logging()
        logger.info("Cloud Logging activé")
    except Exception as e:
        logger.warning(f"Cloud Logging non disponible: {e}")


# Configuration CORS
allowed_origins = settings.allowed_origins_list
if allowed_origins == ["*"]:
    logger.warning("⚠️ CORS set to allow all origins - not recommended for production")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize resources on startup"""
    setup_telemetry()
    logger.info("API started")
    yield
    logger.info("API stopped")


app = FastAPI(title="ADK Conversational Image Agent API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["POST", "GET", "OPTIONS"],
    allow_headers=["*"],
)


@retry(
    retry=retry_if_exception_type(ServerError),
    wait=wait_exponential(multiplier=1, min=2, max=4),
    stop=stop_after_attempt(2),
)
async def run_agent(
    messages: list[Message],
    message_context: str,
    message_run_button: str,
    ask_create_rules: bool,
    deck_metadata: dict[str, Any],
    user_memory: dict[str, Any],
    user_name: str,
    current_card_id: str,
    current_card_base64: str,
    face_base64: Optional[str],
    max_history: int,
    user_id: str = "default_user",
    session_id: str = None,
    template_config: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """Execute agent workflow"""

    # Create agent
    agent = create_router_agent()
    session_service = InMemorySessionService()

    if session_id is None:
        session_id = str(uuid.uuid4())

    current_card_metadata = get_card_metadata(deck_metadata, current_card_id)

    # Build initial state
    initial_state = {
        "deck_metadata": deck_metadata,
        "current_card_id": current_card_id,
        "user_memory": user_memory,
        "is_deck_modified": False,
        "is_user_modified": False,
        "has_face_base64": False,
        "template_config": template_config,
        "current_card_metadata_title": current_card_metadata["title"],
        "current_card_metadata_cardFamily": current_card_metadata["cardFamily"],
        "current_card_metadata_hueShift": current_card_metadata["hueShift"],
        "current_card_metadata_titleColor": current_card_metadata["titleColor"],
        "current_card_metadata_cardFamilyColor": current_card_metadata["cardFamilyColor"],
        "current_card_metadata_textColor": current_card_metadata["textColor"],
        "current_card_metadata_description": current_card_metadata["description"],
        "template_config_description": template_config["description"],
        "template_config_recommended_tokens": template_config["recommended_tokens"],
        "template_config_description_zone_brightness": template_config[
            "description_zone_brightness"
        ],
        "template_config_title_zone_brightness": template_config["title_zone_brightness"],
        "template_config_family_zone_brightness": template_config["family_zone_brightness"],
        "template_config_is_possible_to_add_custom_element_in_description_zone": template_config[
            "is_possible_to_add_custom_element_in_description_zone"
        ],
    }
    # Add images to state if provided
    if face_base64:
        initial_state["input_face_base64"] = types.Part(
            inline_data=types.Blob(mime_type="image/webp", data=face_base64)
        )
        initial_state["has_face_base64"] = True

    if current_card_base64:
        initial_state["current_card_base64"] = types.Part(
            inline_data=types.Blob(mime_type="image/webp", data=current_card_base64)
        )

    # Create session
    await session_service.create_session(
        app_name="my_card_studio", user_id=user_id, session_id=session_id, state=initial_state
    )

    # Create runner
    runner = Runner(
        agent=agent,
        session_service=session_service,
        app_name="my_card_studio",
    )

    # Format message
    text_formatted = format_conversation_for_agent(
        messages=messages,
        message_context=message_context,
        message_run_button=message_run_button,
        max_history=max_history,
        have_face_base64=bool(face_base64),
        user_name=user_name,
        ask_create_rules=ask_create_rules,
    )

    user_content = types.Content(role="user", parts=[types.Part(text=text_formatted)])

    # Execute agent workflow
    agent_response = await execute_agent_workflow(
        runner=runner,
        user_id=user_id,
        session_id=session_id,
        user_content=user_content,
        formatted_input=text_formatted,
    )

    if not agent_response:
        raise ValueError("Agent returned empty response")

    # Get final session state
    final_response = await finalize_agent_response(
        session_service=session_service,
        user_id=user_id,
        session_id=session_id,
        agent_response=agent_response,
        deck_metadata=deck_metadata,
        user_memory=user_memory,
    )

    return final_response


@trace_agent
@retry(
    retry=retry_if_exception_type(ServerError),
    wait=wait_exponential(multiplier=1, min=2, max=4),
    stop=stop_after_attempt(2),
)
async def execute_agent_workflow(
    runner: Runner, user_id: str, session_id: str, user_content: types.Content, formatted_input: str
) -> dict[str, Any]:
    """Execute the agent workflow"""

    # Capturer la trace_id au début du workflow ADK
    trace_id = get_trace_id()

    agent_response = None
    agents_called = []
    function_calls = []
    total_tokens = 0

    async for event in runner.run_async(
        user_id=user_id, session_id=session_id, new_message=user_content
    ):
        # Track agents
        if event.author and event.author not in agents_called:
            agents_called.append(event.author)

        # Track tokens
        if hasattr(event, "usage_metadata") and event.usage_metadata:
            total_tokens += getattr(event.usage_metadata, "total_token_count", 0)

        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.function_call:
                    # logger.info(f"[{event.author}] Call {part.function_call.name} with {part.function_call.args}")
                    function_calls.append(
                        {
                            "agent": event.author,
                            "function": part.function_call.name,
                            "args": json.dumps(part.function_call.args, ensure_ascii=False)[:5000]
                            if part.function_call.args
                            else None,
                            "result": None,
                            "error": None,
                        }
                    )
                if part.function_response:
                    # logger.info(f"[{event.author}] Response from {part.function_response.name}: {part.function_response.response}")
                    for func_call in reversed(function_calls):
                        if (
                            func_call["function"] == part.function_response.name
                            and func_call["result"] is None
                        ):
                            func_call["result"] = (
                                json.dumps(part.function_response.response, ensure_ascii=False)[
                                    :5000
                                ]
                                if part.function_response.response
                                else None
                            )
                            func_call["error"] = getattr(part.function_response, "error", None)
                            break

        # Capture final response
        if event.is_final_response() and event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    try:
                        parsed = json.loads(part.text)
                        if "response" in parsed and "was_modified" not in parsed:
                            agent_response = parsed
                    except (json.JSONDecodeError, Exception):
                        continue

    # Add tracking data to response
    if agent_response:
        agent_response["_tracking"] = {
            "trace_id": trace_id,
            "agents_called": agents_called,
            "function_calls": function_calls,
            "total_tokens": total_tokens,
            "formatted_input": formatted_input,
        }

    return agent_response


@trace_agent
async def finalize_agent_response(
    session_service,
    user_id: str,
    session_id: str,
    agent_response: dict[str, Any],
    deck_metadata: dict[str, Any],
    user_memory: dict[str, Any],
) -> dict[str, Any]:
    """Finalize the agent response with updated memory states"""

    # Get final session state
    final_session = await session_service.get_session(
        app_name="my_card_studio", user_id=user_id, session_id=session_id
    )

    # Process Card Modification
    output_card_modification = final_session.state.get("output_card_modification")
    card_metadata_modified = None

    if output_card_modification:
        card_metadata_modified = process_card_modification(
            output_card_modification=output_card_modification,
            deck_metadata=deck_metadata,
            card_id=final_session.state.get("current_card_id"),
            template_config=final_session.state.get("template_config"),
        )

    # Process Card Ideas
    output_card_ideas = final_session.state.get("output_card_ideas")
    card_list = None
    if output_card_ideas:
        card_list = output_card_ideas.get("card_list", [])

    # Add info to response
    agent_response.update(
        {
            "card_metadata_modified": card_metadata_modified,
            "has_modification_card_proposal": True if card_metadata_modified else False,
            "card_list": card_list,
            "has_card_list_idea": True if card_list else False,
        }
    )

    return agent_response


@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest, token: str = Depends(verify_token)):
    """Main chat endpoint"""
    start_time = time.time()

    deck_metadata = (
        json.loads(request.current_deck_metadata) if request.current_deck_metadata else {}
    )
    user_memory = json.loads(request.user_memory) if request.user_memory else {}
    template_config = json.loads(request.template_config) if request.template_config else None

    user_id = deck_metadata.get("user_email", "default_user")
    validate_user_email(user_id)
    session_id = str(uuid.uuid4())

    log_data: dict[str, Any] = {
        "timestamp": datetime.utcnow().isoformat(),
        "session_id": session_id,
        "user_id": user_id,
        "current_card_id": request.current_card_id,
        "message_context": request.message_context,
        "message_run_button": request.message_run_button,
        "messages_count": len(request.messages),
        "messages_input": json.dumps(
            [{"role": m.role, "content": m.content} for m in request.messages]
        ),
    }

    result = await run_agent(
        messages=request.messages,
        message_context=request.message_context,
        message_run_button=request.message_run_button,
        ask_create_rules=request.ask_create_rules,
        deck_metadata=deck_metadata,
        user_memory=user_memory,
        user_name=request.user_firstname,
        current_card_id=request.current_card_id,
        current_card_base64=request.current_card_base64,
        max_history=request.max_history,
        face_base64=request.face_base64,
        user_id=user_id,
        session_id=session_id,
        template_config=template_config,
    )

    tracking = result.pop("_tracking", {})
    response_text = result.get("response", "I apologize, but I couldn't process your request.")

    log_data.update(
        {
            "trace_id": tracking.get("trace_id"),
            "agents_called": tracking.get("agents_called", []),
            "function_calls": tracking.get("function_calls", []),
            "total_tokens": tracking.get("total_tokens", 0),
            "formatted_input": tracking.get("formatted_input"),
            "response_text": response_text[:500],
            "task_type": result.get("task_type"),
            "generate_image": result.get("generate_image", False),
            "image_model": result.get("image_model"),
            "is_deck_modified": result.get("is_deck_modified", False),
            "is_user_modified": result.get("is_user_modified", False),
            "card_metadata_modified": result.get("card_metadata_modified"),
            "has_modification_card_proposal": result.get("has_modification_card_proposal", False),
            "card_list": result.get("card_list", []),
            "has_card_list_idea": result.get("has_card_list_idea", False),
            "duration_ms": (time.time() - start_time) * 1000,
        }
    )

    return ChatResponse(
        response=response_text,
        prompt=result.get("prompt"),
        image_model=result.get("image_model"),
        generate_image=result.get("generate_image", False),
        task_type=result.get("task_type"),
        deck_metadata=result.get("deck_metadata", deck_metadata),
        user_memory=result.get("user_memory", user_memory),
        is_deck_modified=result.get("is_deck_modified", False),
        is_user_modified=result.get("is_user_modified", False),
        card_metadata_modified=result.get("card_metadata_modified"),
        has_modification_card_proposal=result.get("has_modification_card_proposal", False),
        has_card_list_idea=result.get("has_card_list_idea", False),
        card_list=result.get("card_list", []),
    )


@app.get("/warm-up")
async def health_check(token: str = Depends(verify_token)):
    """
    Warm-up endpoint - forces Cloud Run to start the instance.
    """
    import time

    start = time.time()

    return {"status": "warmed_up", "startup_time_ms": round((time.time() - start) * 1000, 2)}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
