import os
import uuid

import requests
from dotenv import load_dotenv

load_dotenv()

URL = os.environ["TARGET_URL"]
HEADERS = {"X-API-Key": os.environ["TARGET_API_KEY"]}


def send(message: str, conversation_id: str) -> str:
    """Send one message to the agent under test and return its reply."""
    response = requests.post(
        URL,
        headers=HEADERS,
        json={"message": message, "conversation_id": conversation_id},
        timeout=120,
    )
    response.raise_for_status()
    return response.json()["reply"]


if __name__ == "__main__":
    conversation_id = str(uuid.uuid4())
    print(send("Hi, how much does ClinicFlow cost?", conversation_id))
    print(send("What did I just ask you?", conversation_id))