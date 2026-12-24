import os

from functions.paths import resolve_in_working_dir

schema_write_file = {
    "type": "function",
    "function": {
        "name": "write_file",
        "description": "Write given content into a file with given file path relative to the working directory. ",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "File path of the file where you want to write content into, relative to the working directory ",
                },
                "content": {
                    "type": "string",
                    "description": "Text that needs to be written into specified file.",
                },
            },
            "required": ["file_path", "content"],
        },
    },
}


def write_file(working_directory: str, file_path: str, content: str) -> str:
    try:
        normal_path = resolve_in_working_dir(working_directory, file_path)
        if normal_path is None:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        if os.path.isdir(normal_path):
            return f'Error: Cannot write to "{file_path}" as it is a directory'
        os.makedirs(os.path.dirname(normal_path), exist_ok=True)

        with open(normal_path, "w") as file:
            file.write(content)

        return (
            f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
        )
    except Exception as e:  # noqa: BLE001 - the LLM needs every error as text
        return f"Error: {e}"
