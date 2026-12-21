import argparse
import os

from dotenv import load_dotenv
from openai import OpenAI, types

from call_function import available_functions, call_function
from prompt import system_prompt


def generate_content(
    client: OpenAI, messages: list[dict]
) -> tuple[int, int, types.chat.chat_completion_message.ChatCompletionMessage]:
    response = client.chat.completions.create(
        model="openrouter/free",
        messages=messages,
        tools=available_functions,
    )
    if response.usage is None:
        raise RuntimeError(
            "No usage information returned. The request may have failed."
        )

    return (
        response.usage.prompt_tokens,
        response.usage.completion_tokens,
        response.choices[0].message,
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
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": args.user_prompt},
    ]

    prompt_tokens, resp_tokens, message = generate_content(client, messages)
    if args.verbose:
        print(f"User prompt: {args.user_prompt}")
        print(f"Prompt tokens: {prompt_tokens}")
        print(f"Response tokens: {resp_tokens}")

    if message.tool_calls is not None:
        for tool_call in message.tool_calls:
            result_message = call_function(tool_call, args.verbose)
            if not result_message["content"]:
                raise Exception("The result of the function call is empty.")

            if args.verbose:
                print(f"-> {result_message['content']}")
    else:
        print(message.content)


if __name__ == "__main__":
    main()
