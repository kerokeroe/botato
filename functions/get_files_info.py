import os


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

        return f'Success: "{directory}" is within the working directory'
    except Exception as e:  # noqa: BLE001 - the LLM needs every error as text
        return f"Error: {e}"
