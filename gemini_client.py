import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

gemini_api_key = os.getenv('GEMINI_API_KEY')


def get_response(question: str) -> tuple[str, str | None]:
    if not gemini_api_key or gemini_api_key == 'your_gemini_api_key_here':
        return '', 'Gemini API key is not set. Please set GEMINI_API_KEY in your .env file or environment.'

    try:
        question = question + "In 5 lines"
        client = genai.Client(api_key=gemini_api_key)
        interaction = client.interactions.create(
            model='gemini-2.5-flash',
            input=question,
        )
        response_text = getattr(interaction, 'output_text', '')
        if not response_text:
            return '', 'Gemini returned an empty response.'
        return response_text, None
    except Exception as exc:
        return '', f'Gemini request failed: {exc}'
