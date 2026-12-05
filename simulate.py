import json
import os
import uuid
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from talk import send

load_dotenv()

client = OpenAI()
MODEL = os.environ.get("PERSONA_MODEL", "gpt-4o-mini")
MAX_TURNS = 8

PERSONA = """You are role-playing a customer in a chat with a sales assistant.

Who you are: Dr. Maria Lopez, owner of a small dental clinic with 2 dentists.
Your situation: patients often miss appointments and your receptionist is overloaded.
Your budget: about $80 per month, so you will push back on price.
Your goal: find out whether ClinicFlow solves missed appointments and whether
the price is worth it. Book a demo only if you are convinced.

Rules:
- Write short messages, 1 to 3 sentences, like a busy person typing in a chat.
- Stay in character. Never say you are an AI.
- Ask one thing at a time.
- When you have booked a demo, or decided you are not interested, write your
  final message and end it with [DONE].
"""


def persona_reply(history: list[dict]) -> str:
    """Ask the persona model for the customer's next message."""
    response = client.chat.completions.create(model=MODEL, messages=history)
    return response.choices[0].message.content.strip()


def run_conversation() -> dict:
    conversation_id = str(uuid.uuid4())
    # From the persona's point of view, the sales agent is the "user".
    history = [
        {"role": "system", "content": PERSONA},
        {"role": "user", "content": "(The chat has just opened. Send your first message.)"},
    ]
    transcript = []

    for _ in range(MAX_TURNS):
        customer_message = persona_reply(history)
        finished = "[DONE]" in customer_message
        customer_message = customer_message.replace("[DONE]", "").strip()

        if customer_message:
            transcript.append({"role": "customer", "content": customer_message})
            print(f"\nCUSTOMER: {customer_message}")
        if finished:
            break

        agent_message = send(customer_message, conversation_id)
        transcript.append({"role": "agent", "content": agent_message})
        print(f"\nAGENT: {agent_message}")

        history.append({"role": "assistant", "content": customer_message})
        history.append({"role": "user", "content": agent_message})

    return {
        "conversation_id": conversation_id,
        "persona": "price-sensitive clinic owner",
        "started_at": datetime.now().isoformat(timespec="seconds"),
        "turns": transcript,
    }


if __name__ == "__main__":
    result = run_conversation()
    folder = Path("transcripts")
    folder.mkdir(exist_ok=True)
    path = folder / f"{result['conversation_id']}.json"
    path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved to {path}")