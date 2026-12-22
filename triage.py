from pathlib import Path
from typing import Literal
from dotenv import load_dotenv
from pydantic import BaseModel
from google import genai
from google.genai import types

# Load GEMINI_API_KEY from the .env file in the same folder
load_dotenv(Path(__file__).with_name(".env"))

# 1. Define the strict form (schema)
class TriageResult(BaseModel):
    problem: Literal["login", "grades", "deadline", "other"]
    urgent: bool
    short_note: str

# 2. Initialize the client (reads GEMINI_API_KEY from environment automatically)
client = genai.Client()

def analyze_email(raw_email: str) -> TriageResult:
    """Sends one messy email to the LLM and gets back a guaranteed TriageResult."""
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=f"Read this student support email and extract the fields:\n\n{raw_email}",
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=TriageResult,
            temperature=0.0,
        ),
    )
    return TriageResult.model_validate_json(response.text)

# 3. Real messy emails to test
raw_emails = [
    "Hi sir, my student portal is locked and my exam form closes tonight!",
    "Hello, when will the midterm grades for Software Engineering be posted?",
    "Happy Friday everyone, have a great weekend!",
]

# 4. Run the pipeline
for email in raw_emails:
    result = analyze_email(email)

    if result.problem == "other" or not result.short_note.strip():
        route = "HUMAN_CHECK"
    elif result.problem == "deadline" and result.urgent:
        route = "EXAM_DESK"
    elif result.urgent:
        route = "URGENT_TEAM"
    else:
        route = "NORMAL_QUEUE"

    print(f"[{route}] ({result.problem}) {result.short_note}")