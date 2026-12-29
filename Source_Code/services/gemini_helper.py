import time
MODELS = ["gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-3.1-flash-lite"]
def generate(client, contents, config=None):
    last_error = None
    for model in MODELS:
        try:
            return client.models.generate_content(
                model=model, contents=contents, config=config)
        except Exception as error:
            print(f"{model} failed:", error)
            last_error = error
            time.sleep(1)
    raise last_error