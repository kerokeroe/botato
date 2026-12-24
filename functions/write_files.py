import os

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
        working_dir_abs = os.path.abspath(working_directory)
        target_path = os.path.join(working_dir_abs, file_path)
        normal_path = os.path.normpath(target_path)

        if os.path.commonpath([working_dir_abs, normal_path]) != working_dir_abs:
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
