import os
import subprocess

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

        if not normal_path[-3:]== ".py":
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", normal_path]
        if args!= None and len(args)!=0:
            command.extend(args)

        result = subprocess.run(command, capture_output=True, text=True, timeout=30)
        return_val = []
        if result.returncode!=0:
            return_val.append(f"Process exited with code {result.returncode}")
        if len(result.stderr) == 0 and len(result.stdout)==0:
            return_val.append("No output produced") 
        else:
            return_val.append(f"STDOUT: {result.stdout}")
            return_val.append(f"STDERR: {result.stderr}")

        return "\n".join(return_val)
    except Exception as e:
        return f"Error: executing Python file: {e}"
    