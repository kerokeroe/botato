import json
from collections.abc import Callable

from functions.get_file_content import get_file_content, schema_get_file_content
from functions.get_files_info import get_files_info, schema_get_files_info
from functions.run_python_file import run_python_file, schema_run_python_file
from functions.write_files import schema_write_file, write_file

available_functions = [
    schema_get_files_info,
    schema_get_file_content,
    schema_run_python_file,
    schema_write_file,
]

TOOLS_NEEDING_APPROVAL = {"write_file", "run_python_file"}


def ask_user(question: str) -> bool:
    answer = input(question)
    return answer.strip().lower() == "y"


def approve_all(question: str) -> bool:
    return True


def call_function(
    tool_call,
    verbose: bool = False,
    confirm: Callable[[str], bool] = ask_user,
    working_directory: str = "./calculator",
) -> dict:
    function_name = tool_call.function.name
    function_args = json.loads(tool_call.function.arguments or "{}")

    function_map: dict[str, Callable[..., str]] = {
        "get_file_content": get_file_content,
        "run_python_file": run_python_file,
        "write_file": write_file,
        "get_files_info": get_files_info,
    }
    if verbose == True:
        print(f" - Calling function: {function_name}({function_args})")
    else:
        print(f" - Calling function: {function_name}")

    if function_name not in function_map:
        return {
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": f"Error: Unknown function: {function_name}",
        }
    function_args["working_directory"] = working_directory
    if function_name in TOOLS_NEEDING_APPROVAL and not confirm(
        f"Allow {function_name}({function_args})? [y/N] "
    ):
        return {
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": f"Error: the user refused to run {function_name}",
        }

    try:
        result = function_map[function_name](**function_args)
    except TypeError as error:
        # The model sent argument names the tool doesn't have, or left one out.
        # Tell it, so it can correct the call instead of crashing the agent.
        result = f"Error: invalid arguments for {function_name}: {error}"

    return {
        "role": "tool",
        "tool_call_id": tool_call.id,
        "content": result,
    }
