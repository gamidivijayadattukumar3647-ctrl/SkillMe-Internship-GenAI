import os

from openai import AuthenticationError, OpenAI


def ask_llm(question):
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        print("Error: GROQ_API_KEY is not set.")
        print("Set it in PowerShell with: $env:GROQ_API_KEY='your-new-key'")
        return

    client = OpenAI(
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1",
    )

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful assistant. Provide a valid answer in 2 sentences.",
                },
                {"role": "user", "content": question},
            ],
            temperature=0.3,
        )
    except AuthenticationError:
        print("Error: Authentication failed (HTTP 401).")
        print("Your Groq API key is missing, invalid, expired, or revoked.")
        print("Create a new key and set GROQ_API_KEY again.")
        return

    answer = response.choices[0].message.content
    print(f"Answer: {answer}")
    print("=" * 60)


while True:
    question = input("Enter a Query:")
    if question.lower().strip() == "quit":
        break
    ask_llm(question)
