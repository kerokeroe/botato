import os

schema_get_files_info = {
    "type": "function",
    "function": {
        "name": "get_files_info",
        "description": "Lists files in a specified directory relative to the working directory, providing file size and directory status",
        "parameters": {
            "type": "object",
            "properties": {
                "directory": {
                    "type": "string",
                    "description": "Directory path to list files from, relative to the working directory (default is the working directory itself)",
                },
            },
        },
    },
}


def get_files_info(working_directory: str, directory: str = ".") -> str:
    """
    Get information about files in the specified directory.

    Args:
        working_directory (str): The base working directory.
        directory (str): The target directory to scan for files. Defaults to the current directory.

    Returns:
        str: A string containing information about the files in the specified directory.
    """

    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))

        common_dir = os.path.commonpath([working_dir_abs, target_dir])
        if common_dir != working_dir_abs:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'
        if len(os.listdir(target_dir)) == 0:
            return "Error: there are no files in this directory"
        contents = []
        for item in sorted(os.listdir(target_dir)):
            item_path = os.path.join(target_dir, item)
            item_size = os.path.getsize(item_path)
            contents.append(
                f"- {item}: file_size={item_size} bytes, {'is_dir=True' if os.path.isdir(item_path) else 'is_dir=False'}"
            )

        return "\n".join(contents)
    except Exception as e:  # noqa: BLE001 - the LLM needs every error as text
        return f"Error: {e}"
