import argparse
import os
import sys
import time
from collections.abc import Callable

import openai
from dotenv import load_dotenv
from openai import OpenAI, types

from call_function import approve_all, ask_user, available_functions, call_function
from prompt import system_prompt

# Seconds to wait before each new try when the API call fails.
RETRY_DELAYS_SECONDS = (10, 30, 60)
# Exit code for "the model API stayed unavailable", so scripts can tell it
# apart from the agent failing at its task (exit code 1).
API_UNAVAILABLE_EXIT_CODE = 3


def is_retryable(error: openai.APIError) -> bool:
    """True for errors that may go away if we wait: rate limits, outages."""
    if isinstance(error, openai.APIConnectionError):  # also covers timeouts
        return True
    if isinstance(error, openai.APIStatusError):
        # 404 is what the free router returns when no free model is available.
        return error.status_code in (404, 408, 429) or error.status_code >= 500
    return False


def create_with_retry(
    client: OpenAI,
    sleep: Callable[[float], None] = time.sleep,
    **request,
):
    """Call the chat API, waiting and trying again on errors that may pass."""
    for delay in RETRY_DELAYS_SECONDS:
        try:
            return client.chat.completions.create(**request)
        except openai.APIError as error:
            if not is_retryable(error):
                raise
            print(
                f"API error ({type(error).__name__}), retrying in {delay} s...",
                file=sys.stderr,
            )
            sleep(delay)
    return client.chat.completions.create(**request)  # last try: errors go up


def generate_content(
    client: OpenAI, messages: list[dict]
) -> tuple[int, int, types.chat.chat_completion_message.ChatCompletionMessage]:
    response = create_with_retry(
        client,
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
    parser.add_argument(
        "--yes",
        action="store_true",
        help="Allow all file writes and script runs without asking",
    )
    parser.add_argument(
        "--workdir",
        default="./calculator",
        help="Folder the agent may work in (default: ./calculator)",
    )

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

    prompt_tokens, resp_tokens = 0, 0

    if args.verbose:
        print(f"User prompt: {args.user_prompt}")
    for _ in range(20):
        try:
            new_prompt_tokens, new_resp_tokens, message = generate_content(
                client, messages
            )
        except openai.APIError as error:
            print(f"Error: the model API is unavailable: {error}", file=sys.stderr)
            sys.exit(API_UNAVAILABLE_EXIT_CODE)
        prompt_tokens += new_prompt_tokens
        resp_tokens += new_resp_tokens
        messages.append(message)

        if message.tool_calls is not None:
            for tool_call in message.tool_calls:
                result_message = call_function(
                    tool_call,
                    verbose=args.verbose,
                    confirm=approve_all if args.yes else ask_user,
                    working_directory=args.workdir,
                )
                if not result_message["content"]:
                    raise RuntimeError("The result of the function call is empty.")
                messages.append(result_message)
        else:
            print(message.content)
            break
    else:
        print(
            "Error: the number of iterations reached the limit without the final answer."
        )
        sys.exit(1)
    if args.verbose:
        print(f"Prompt tokens: {prompt_tokens}")
        print(f"Response tokens: {resp_tokens}")


if __name__ == "__main__":
    main()
