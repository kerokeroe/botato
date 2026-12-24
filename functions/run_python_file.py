import os
import subprocess

schema_run_python_file = {
    "type": "function",
    "function": {
        "name": "run_python_file",
        "description": "Runs a python program in a specified file path relative to the working directory.",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "File path of the file where the program lies, relative to the working directory ",
                },
                "args": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Arguments for a given python program",
                },
            },
            "required": ["file_path"],
        },
    },
}


def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.join(working_dir_abs, file_path)
        normal_path = os.path.normpath(target_dir)

        if os.path.commonpath([working_dir_abs, normal_path]) != working_dir_abs:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(normal_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not normal_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", normal_path]
        if args:
            command.extend(args)

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=30,
            cwd=working_dir_abs,
            check=False,
        )
        return_val = []
        if result.returncode != 0:
            return_val.append(f"Process exited with code {result.returncode}")
        if len(result.stderr) == 0 and len(result.stdout) == 0:
            return_val.append("No output produced")
        else:
            return_val.append(f"STDOUT: {result.stdout}")
            return_val.append(f"STDERR: {result.stderr}")

        return "\n".join(return_val)
    except Exception as e:  # noqa: BLE001 - the LLM needs every error as text
        return f"Error: executing Python file: {e}"
