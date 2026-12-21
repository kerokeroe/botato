from functions.get_file_content import schema_get_file_content
from functions.get_files_info import schema_get_files_info
from functions.run_python_file import schema_run_python_file
from functions.write_files import schema_write_file
from collections.abc import Callable

import json

available_functions = [
    schema_get_files_info,
    schema_get_file_content,
    schema_run_python_file,
    schema_write_file,
]


def call_function(tool_call, verbose: bool = False) -> dict:
    function_name = tool_call.function.name
    function_args = json.loads(tool_call.function.arguments or "{}")
    id = tool_call.id

    function_map: dict[str, Callable[..., str]] = {
    "get_file_content": get_file_content,
    "run_python_file": run_python_file,
    "write_file": write_file,
    "get_files_info": get_files_info
}
    if verbose: 
        print(f" - Calling function: {function_name}({function_args})")
    else: 
        print(f" - Calling function: {function_name}({function_args})") 
