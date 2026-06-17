import os
from google import genai
from google.genai import types
from config.settings import GEMINI_API_KEY, GEMINI_MODEL

client = genai.Client(api_key=GEMINI_API_KEY)


def generate(prompt: str, temperature: float = 0.3) -> str:
    """
    Call Gemini with a prompt. Returns text response.
    Low temperature = more deterministic, factual output.
    """
    try:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=temperature,
                max_output_tokens=8192,
            ),
        )
        return response.text

    except Exception as e:
        print(f"[Gemini] Error: {e}")
        return f"[Gemini Error] {e}"


def generate_structured(prompt: str) -> str:
    """
    For structured/analytical tasks — lower temperature.
    """
    return generate(prompt, temperature=0.1)