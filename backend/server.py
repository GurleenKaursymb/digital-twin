
import os
import json
from pathlib import Path

import boto3
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

from context import prompt


# --------------------------------------------------
# 1. LOAD ENVIRONMENT VARIABLES
# --------------------------------------------------

BACKEND_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BACKEND_DIR.parent

load_dotenv(BACKEND_DIR / ".env")

AWS_REGION = os.getenv("DEFAULT_AWS_REGION", "ap-south-1")

BEDROCK_MODEL_ID = os.getenv(
    "BEDROCK_MODEL_ID",
    "amazon.nova-micro-v1:0"
)

USE_S3 = os.getenv("USE_S3", "false").lower() == "true"
S3_BUCKET = os.getenv("S3_BUCKET", "")

memory_dir_setting = Path(
    os.getenv("MEMORY_DIR", "../memory")
)

if memory_dir_setting.is_absolute():
    MEMORY_DIR = memory_dir_setting
else:
    MEMORY_DIR = (BACKEND_DIR / memory_dir_setting).resolve()

# Lambda has a read-only filesystem except for /tmp.
# When S3 is enabled, local memory storage is not needed.
if not USE_S3:
    MEMORY_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. CONNECT TO AMAZON BEDROCK
# --------------------------------------------------

bedrock_client = boto3.client(
    "bedrock-runtime",
    region_name=AWS_REGION
)

s3_client = boto3.client(
    "s3",
    region_name=AWS_REGION
)


# --------------------------------------------------
# 3. CREATE FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="AI Digital Twin API",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        os.getenv("CORS_ORIGINS", "")
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# --------------------------------------------------
# 4. REQUEST AND RESPONSE MODELS
# --------------------------------------------------

class ChatRequest(BaseModel):
    message: str
    session_id: str


class ChatResponse(BaseModel):
    response: str
    session_id: str


# --------------------------------------------------
# 5. LOAD CONVERSATION HISTORY
# --------------------------------------------------

def load_conversation(session_id: str):

    if USE_S3:

        if not S3_BUCKET:
            raise ValueError("S3_BUCKET is not configured.")

        try:
            response = s3_client.get_object(
                Bucket=S3_BUCKET,
                Key=f"{session_id}.json"
            )

            data = json.loads(
                response["Body"].read().decode("utf-8")
            )

            return data

        except s3_client.exceptions.NoSuchKey:
            return []

        except Exception as error:
            print(f"Error loading from S3: {error}")
            raise

    else:

        file_path = MEMORY_DIR / f"{session_id}.json"

        if not file_path.exists():
            return []

        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)


# --------------------------------------------------
# 6. SAVE CONVERSATION HISTORY
# --------------------------------------------------

def save_conversation(session_id: str, conversation: list):

    conversation_json = json.dumps(
        conversation,
        ensure_ascii=False,
        indent=2
    )

    if USE_S3:

        if not S3_BUCKET:
            raise ValueError("S3_BUCKET is not configured.")

        s3_client.put_object(
            Bucket=S3_BUCKET,
            Key=f"{session_id}.json",
            Body=conversation_json.encode("utf-8"),
            ContentType="application/json"
        )

    else:

        file_path = MEMORY_DIR / f"{session_id}.json"

        with open(file_path, "w", encoding="utf-8") as file:
            file.write(conversation_json)


# --------------------------------------------------
# 7. CONVERT SAVED MESSAGES TO BEDROCK FORMAT
# --------------------------------------------------

def convert_to_bedrock_format(conversation: list):

    bedrock_messages = []

    for message in conversation:

        role = message.get("role")
        content = message.get("content", "")

        if role not in ["user", "assistant"]:
            continue

        if isinstance(content, str):

            content = [
                {"text": content}
            ]

        elif isinstance(content, list):

            content = [
                item for item in content
                if isinstance(item, dict) and "text" in item
            ]

        else:
            continue

        if not content:
            continue

        bedrock_messages.append({
            "role": role,
            "content": content
        })

    return bedrock_messages


# --------------------------------------------------
# 8. RETRIEVE EXACT MEMORY
# --------------------------------------------------

def get_first_user_message(conversation: list):

    for message in conversation:

        if message.get("role") == "user":

            content = message.get("content", "")

            if isinstance(content, str):
                return content

            if isinstance(content, list):

                for item in content:

                    if isinstance(item, dict) and "text" in item:
                        return item["text"]

    return None


# --------------------------------------------------
# 9. SEND MESSAGE TO AMAZON BEDROCK
# --------------------------------------------------

def call_bedrock(conversation: list, user_message: str):

    previous_messages = conversation[-50:]

    messages = convert_to_bedrock_format(previous_messages)

    messages.append({
        "role": "user",
        "content": [
            {"text": user_message}
        ]
    })

    history_text = json.dumps(
        previous_messages,
        ensure_ascii=False,
        indent=2
    )

    print("\n========== BEDROCK MEMORY DEBUG ==========")

    print(f"Previous messages loaded: {len(previous_messages)}")
    print(f"Messages sent to Bedrock: {len(messages)}")
    print(f"Current user message: {user_message}")

    print("\nConverted Bedrock messages:")
    print(json.dumps(messages, indent=2, ensure_ascii=False))

    print("\n========== END MEMORY DEBUG =============\n")

    system_instructions = [
        {
            "text": prompt()
        },
        {
            "text": f"""
IMPORTANT CONVERSATION MEMORY INSTRUCTIONS:

You have access to the user's conversation history below.

Use this history to answer questions about previous messages.

If the user asks what they previously said,
look for the relevant user message.

If the user asks what you previously said,
look for the relevant assistant message.

Use the available conversation history.
Do not claim that you cannot access conversation history
when the required information is present.

Do not invent information.

CONVERSATION HISTORY:

{history_text}
"""
        }
    ]

    response = bedrock_client.converse(
        modelId=BEDROCK_MODEL_ID,
        system=system_instructions,
        messages=messages,
        inferenceConfig={
            "maxTokens": 2000,
            "temperature": 0.7,
            "topP": 0.9
        }
    )

    assistant_response = (
        response["output"]["message"]["content"][0]["text"]
    )

    return assistant_response


# --------------------------------------------------
# 10. ROOT ENDPOINT
# --------------------------------------------------

@app.get("/")
def root():

    return {
        "message": "AI Digital Twin API is running!"
    }


# --------------------------------------------------
# 11. HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "model": BEDROCK_MODEL_ID,
        "region": AWS_REGION
    }


# --------------------------------------------------
# 12. CHAT ENDPOINT
# --------------------------------------------------

@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    session_id = request.session_id
    user_message = request.message

    # Load previous conversation.
    conversation = load_conversation(session_id)

    print(f"\nSession ID: {session_id}")
    print(f"Loaded {len(conversation)} previous messages.")

    normalized_message = user_message.lower()

    # Handle exact first-message recall directly.
    if (
        "first message" in normalized_message
        or "very first message" in normalized_message
    ):

        first_message = get_first_user_message(conversation)

        if first_message:

            assistant_response = (
                f'Your first message in this session was: "{first_message}"'
            )

        else:

            assistant_response = (
                "There are no previous user messages in this session."
            )

    else:

        # Let Bedrock handle normal conversations.
        assistant_response = call_bedrock(
            conversation,
            user_message
        )

    # Save current user message.
    conversation.append({
        "role": "user",
        "content": user_message
    })

    # Save assistant response.
    conversation.append({
        "role": "assistant",
        "content": assistant_response
    })

    save_conversation(session_id, conversation)

    return ChatResponse(
        response=assistant_response,
        session_id=session_id
    )


# --------------------------------------------------
# 13. GET CONVERSATION
# --------------------------------------------------

@app.get("/conversation/{session_id}")
def get_conversation(session_id: str):

    conversation = load_conversation(session_id)

    return {
        "session_id": session_id,
        "conversation": conversation
    }


# --------------------------------------------------
# 14. START SERVER
# --------------------------------------------------

if __name__ == "__main__":

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000
    )
