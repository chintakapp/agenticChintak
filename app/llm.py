from openai import OpenAI
from app.config import settings

GROQ_KEYS = [
    settings.GROQ_API_KEY_1,
    settings.GROQ_API_KEY_2,
    settings.GROQ_API_KEY_3,
    settings.GROQ_API_KEY_4,
    settings.GROQ_API_KEY_5
]


def call_llm(messages, temperature=0.7, model="llama-3.3-70b-versatile", json_mode=False):

    for key in GROQ_KEYS:

        try:

            client = OpenAI(
                api_key=key,
                base_url="https://api.groq.com/openai/v1"
            )

            kwargs = {
                "model": model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": 800
            }

            if json_mode:
                kwargs["response_format"] = {"type": "json_object"}

            response = client.chat.completions.create(**kwargs)

            return response.choices[0].message.content

        except Exception as e:

            if "rate_limit" in str(e).lower() or "quota" in str(e).lower():
                continue
            else:
                raise e

    raise Exception("All GROQ API keys exhausted")