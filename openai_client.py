import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


def get_response(question: str) -> tuple[str, str | None]:
    openai_api_key = os.getenv('OPENAI_API_KEY')
    if not openai_api_key or openai_api_key == 'your_openai_api_key_here':
        return '', 'OpenAI API key is not set. Please set OPENAI_API_KEY in your .env file or environment.'

    client = OpenAI(api_key=openai_api_key)
    try:
        response = client.responses.create(
            model='gpt-5.5',
            input=question,
        )
        response_text = getattr(response, 'output_text', '')
        if not response_text:
            output = getattr(response, 'output', None)
            if output:
                if isinstance(output, list) and len(output) > 0:
                    first_item = output[0]
                    if hasattr(first_item, 'content') and first_item.content:
                        content = first_item.content
                        if isinstance(content, list) and len(content) > 0:
                            response_text = ''.join(str(item) for item in content)
                        else:
                            response_text = str(content)
        if not response_text:
            return '', 'OpenAI returned an empty response.'
        return response_text, None
    except Exception as exc:
        return '', f'OpenAI request failed: {exc}'
