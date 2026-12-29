import os
import json
from google import genai
from google.genai import types
from services.gemini_helper import generate
def translate_texts(texts, language):
    try:
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        response = generate(
            client,
            contents=json.dumps(texts, ensure_ascii=False),
            config=types.GenerateContentConfig(
                system_instruction=(
                    f"Translate each string into simple {language}. "
                    "Keep medicine names, salt names and numbers unchanged. "
                    "Do not add or remove any information. "
                    "Return a JSON array with the same length and order."),
                response_mime_type="application/json"))
        result = json.loads(response.text)
        if isinstance(result, list) and len(result) == len(texts):
            return result
    except Exception as error:
        print("Translation Error:", error)
    return None