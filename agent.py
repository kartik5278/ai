from dotenv import load_dotenv
from litellm import completion
import os

# Load environment variables from the .env file
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

def generate_response(messages: list[dict]) -> str:
    """Call LLM to get response"""
    response = completion(
        model="gemini/gemini-2.0-flash",
        messages=messages,
        max_tokens=1024
    )
    return response.choices[0].message.content


messages = [
    {"role": "system", "content": "You are an expert software engineer that prefers functional programming."},
    {"role": "user", "content": "Write a function to swap the keys and values in a dictionary."}
]

response = generate_response(messages)
print(response)

# Second query without including the previous response
messages = [
    {"role": "assistant", "content": response},
    {"role": "user", "content": "Update the function to include documentation."}
]

response = generate_response(messages)
print(response)