
import os
import json

from dotenv import load_dotenv
from groq import Groq

from database import (
    initialize_database,
    get_all_memories,
    save_memory,
)

# Load environment variables
load_dotenv()

# Initialize database
initialize_database()

# Initialize Groq
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY .env file mein nahi mili.")

client = Groq(api_key=api_key)

MODEL = "openai/gpt-oss-20b"


# NEXORA AI Instructions
SYSTEM_PROMPT = """
You are NEXORA AI, an intelligent AI assistant.

Your identity is NEXORA AI.
Be helpful, clear, friendly, and accurate.
Never claim to be ChatGPT.
Answer honestly and do not invent facts.
If uncertain, clearly say so.
Use simple language and structured answers when helpful.

You may receive saved information about the user.
Use it only when relevant.
Never invent personal information.
"""


# Retrieve saved memories
def get_memory_context():

    memories = get_all_memories()

    if not memories:
        return ""

    memory_list = "\n".join(
        f"- {item['memory']}"
        for item in memories
    )

    return f"""

Saved information about the user:

{memory_list}

Use these memories only when relevant.
"""


# Generate AI response
def get_ai_response(messages):

    conversation = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT + get_memory_context()
        }
    ]

    conversation.extend(messages)

    response = client.chat.completions.create(
        model=MODEL,
        messages=conversation,
        temperature=0.5,
    )

    return response.choices[0].message.content


# Automatically extract useful long-term memories
def extract_and_save_memories(messages):

    try:

        # Only analyze information stated by the user
        user_messages = [
            message
            for message in messages
            if message["role"] == "user"
        ]

        if not user_messages:
            return

        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": """
You are NEXORA AI's long-term memory extraction system.

Analyze the user's messages and identify useful,
clearly stated long-term information.

Examples:
- Preferred name
- Skills and interests
- Learning preferences
- Long-term goals
- Ongoing projects
- Explicitly stated preferences

Rules:
1. Extract only facts clearly stated by the user.
2. Do not treat questions as facts about the user.
3. Ignore greetings and temporary requests.
4. Do not infer sensitive personal information.
5. Do not save passwords, API keys or secrets.
6. Do not save information the user says to forget.
7. Avoid saving duplicate or nearly identical facts.
8. Save only useful information likely to matter later.

Return valid JSON only in this format:

{
    "memories": [
        "User prefers Python for programming projects."
    ]
}

If nothing useful is found, return:
{"memories": []}
"""
                },
                {
                    "role": "user",
                    "content": json.dumps(
                        user_messages,
                        ensure_ascii=False
                    )
                }
            ],
            temperature=0,
            max_tokens=500,
        )

        result = response.choices[0].message.content.strip()

        # Remove Markdown code fences if present
        if result.startswith("```"):
            result = result.replace("```json", "")
            result = result.replace("```", "").strip()

        data = json.loads(result)

        memories = data.get("memories", [])

        if isinstance(memories, list):

            for memory in memories:

                if isinstance(memory, str) and memory.strip():
                    save_memory(memory)

    except Exception as error:
        print(f"Memory extraction error: {error}")


# Generate conversation title
def generate_conversation_title(first_message):

    try:

        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Generate a short, meaningful title "
                        "for a chatbot conversation. "
                        "Use 2 to 5 words. "
                        "Return only the title, without quotes."
                    )
                },
                {
                    "role": "user",
                    "content": first_message
                }
            ],
            temperature=0.2,
            max_tokens=30,
        )

        title = response.choices[0].message.content.strip()
        title = title.strip('"').strip("'")

        return title[:60] if title else first_message[:40]

    except Exception:
        return " ".join(first_message.split()[:5])[:40]
