from functions.run_python_file import run_python_file

dirs = ["main.py", "main.py", "tests.py", "../main.py", "nonexistent.py", "lorem.txt"]

args = [
    [], ["3 + 5"], [], [], [], []
]

for i in range(0, len(dirs)):
    print(run_python_file("calculator", dirs[i], args[i] ))