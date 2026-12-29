import os
import json
from pathlib import Path
from services.gemini_helper import generate
from google import genai
from google.genai import types
def read_medicine_pack(image_path):
    ext = Path(image_path).suffix.lower().lstrip(".")
    mime = "image/jpeg" if ext == "jpg" else f"image/{ext}"
    try:
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        response = generate(
            client,
            contents=[
                types.Part.from_bytes(
                    data=Path(image_path).read_bytes(), mime_type=mime),
                'Read this medicine pack. Return JSON: {"name": "brand name '
                'with strength", "salt": "Salt (strength) + Salt (strength)"}. '
                'Example salt: Paracetamol (650mg). Use only clearly printed '
                'text. Use "" for anything you cannot read.'],
            config=types.GenerateContentConfig(
                response_mime_type="application/json"))
        data = json.loads(response.text)
        return str(data.get("name") or "").strip(), str(data.get("salt") or "").strip()
    except Exception as error:
        print("Photo Read Error:", error)
        return "", ""