import os
import json
import time
from services.gemini_helper import generate
from google import genai
from google.genai import types
def get_additional_medicine_details(medicine):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return {"success": False, "message": "Gemini API key not found."}
    prompt = f"""
Medicine from database:
{json.dumps(medicine, ensure_ascii=False)}
Return JSON with exactly these keys, each a short simple English string:
"uses", "how_it_works", "who_can_use", "who_should_avoid",
"when_to_take", "precautions", "pregnancy_breastfeeding",
"storage", "important_warnings"
Rules:
- Use the exact salt, strength and dosage form.
- Give general information. Never give a personal dose.
- Do not invent facts. If something depends on the patient,
  say to ask a doctor or pharmacist."""
    for attempt in range(3):
        try:
            client = genai.Client(api_key=api_key)
            response = generate(
                client,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json"))
            details = json.loads(response.text)
            if isinstance(details, dict):
                return {"success": True, "details": details}
        except Exception as error:
            print(f"Gemini Attempt {attempt + 1} Failed:", error)
        if attempt < 2:
            time.sleep(2)
    return {"success": False, "message": "Gemini service is unavailable."}