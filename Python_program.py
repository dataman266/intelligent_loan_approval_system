import os
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

# Get API credentials from environment
api_key = os.getenv("ANTHROPIC_API_KEY")
base_url = os.getenv("ANTHROPIC_BASE_URL", "https://api.anthropic.com")

if not api_key:
    raise ValueError("ANTHROPIC_API_KEY environment variable is required. Set it in .env file.")

client = OpenAI(
    api_key=api_key,
    base_url=base_url
)

response = client.chat.completions.create(
    model="global.anthropic.claude-haiku-4-5-20251001-v1:0",
    messages=[
        {
            "role": "user",
            "content": "What is the capital of canada?"
            }
    ],
    temperature=0.7
)

print(response.choices[0].message.content)
