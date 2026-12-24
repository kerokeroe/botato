import os

import config
from functions.paths import resolve_in_working_dir

schema_get_file_content = {
    "type": "function",
    "function": {
        "name": "get_file_content",
        "description": "Returns file contents in a specified file path relative to the working directory, with 10000 characters maximum.",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "File path of the file where the content lies, relative to the working directory ",
                },
            },
            "required": ["file_path"],
        },
    },
}


def get_file_content(working_directory: str, file_path: str) -> str:
    try:
        normalised_path = resolve_in_working_dir(working_directory, file_path)
        if normalised_path is None:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(normalised_path):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        file_contents_string = ""
        with open(normalised_path, "r") as f:
            file_contents_string = f.read(config.MAX_CHARS)

            if f.read(1):
                file_contents_string += f'[...File "{file_path}" truncated at {config.MAX_CHARS} characters]'
        return file_contents_string

    except Exception as e:  # noqa: BLE001 - the LLM needs every error as text
        return f"Error: {e}"
