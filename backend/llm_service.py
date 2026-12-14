import os
from google import genai
from google.genai import types


def generate_answer(prompt):
    client = genai.Client(
        api_key=os.environ["GEMINI_API_KEY"]
    )

    response = client.models.generate_content(
        model=os.environ["GEMINI_MODEL"],
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.2
        )
    )

    return response.text


if __name__ == "__main__":
    print(generate_answer(
        "Explain what a commemorative plaque is in one sentence."
    ))