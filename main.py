import argparse
import os

from dotenv import load_dotenv
from openai import OpenAI


def generate_content(
    client: OpenAI, messages: list[dict]
) -> tuple[int, int, str | None]:
    response = client.chat.completions.create(
        model="openrouter/free",
        messages=messages,
    )
    if response.usage is None:
        raise RuntimeError(
            "No usage information returned. The request may have failed."
        )
    return (
        response.usage.prompt_tokens,
        response.usage.completion_tokens,
        response.choices[0].message.content,
    )


def main():
    parser = argparse.ArgumentParser(description="botato: ask an LLM a question")
    parser.add_argument("user_prompt", type=str, help="Question to send to the LLM")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")

    args = parser.parse_args()

    load_dotenv()
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if api_key is None:
        raise RuntimeError(
            "OPENROUTER_API_KEY environment variable is not set. Please set it in your .env file."
        )

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )
    messages = [{"role": "user", "content": args.user_prompt}]

    prompt_tokens, resp_tokens, content = generate_content(client, messages)
    if args.verbose:
        print(f"User prompt: {args.user_prompt}")
        print(f"Prompt tokens: {prompt_tokens}")
        print(f"Response tokens: {resp_tokens}")

    print(content)


if __name__ == "__main__":
    main()
