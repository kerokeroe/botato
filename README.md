# botato

[![Tests](https://github.com/kerokeroe/botato/actions/workflows/test.yml/badge.svg)](https://github.com/kerokeroe/botato/actions/workflows/test.yml)

A small AI coding agent for the command line, written in Python.
You describe a task in plain English. botato asks an LLM what to do, runs the
tools the model asks for (list files, read a file, write a file, run a Python
script), sends the results back, and repeats until the model has a final answer.

It works on the sample project in `calculator/`, and it can find and fix a bug
there by itself.

> Built while following the boot.dev course "Build an AI Agent in Python".

## Demo

```
$ uv run main.py "how does the calculator render results to the console?"
 - Calling function: get_files_info
 - Calling function: get_file_content
 - Calling function: get_file_content
 - Calling function: run_python_file
The calculator renders results to the console as a formatted JSON string
with 2-space indentation...
```

Bug-fixing test: after breaking operator precedence in
`calculator/pkg/calculator.py` (so `3 + 7 * 2` returned 20), the agent was
asked `"Fix the bug: 3 + 7 * 2 shouldn't be 20."`. It explored the files,
restored the correct precedence and the calculator's tests passed again.

## How it works

```
user prompt
    ↓
┌─→ send the conversation to the LLM (with the list of tools)
│       ↓
│   model asks for tools? ── no ──→ print the final answer, stop
│       ↓ yes
│   run each tool, add the results to the conversation
└───────┘        (at most 20 rounds, then exit with code 1)
```

- **The conversation is the agent's memory.** Each round, the model's message
  and one result per tool call are added to the history, and the whole history
  is sent again.
- **The model only asks; the program decides.** The LLM sends a tool name and
  arguments. `call_function.py` checks the name and runs the real function.
- **Tools always return text, errors too** (`Error: ...`), so the model can read
  what went wrong and try something else instead of crashing the program.

## Tools

| Tool | What it does |
|---|---|
| `get_files_info` | Lists a directory: name, size, whether it is a directory |
| `get_file_content` | Reads a file (cut off after 10,000 characters) |
| `write_file` | Creates or overwrites a file, making parent folders if needed |
| `run_python_file` | Runs a `.py` file with optional arguments (30 s timeout) |

## Safety

The agent is limited to one working directory (`calculator/`), and the model
cannot change that: the program adds the directory to every call itself.

- **Path traversal protection.** Every tool turns the requested path into a
  normalized absolute path and checks with `os.path.commonpath` that it is
  inside the working directory. Requests like `../.env` or `/bin` are refused.
- **Scripts run inside the working directory** (`cwd`), with a timeout.
- **You approve every change.** Before the agent writes a file or runs a
  script, botato shows the call and asks `[y/N]`. If you refuse, the model is
  told so and the tool does not run. Listing and reading files never ask.

Known limit: this is not a real sandbox. A Python script the agent writes and
runs could still open files outside `calculator/`. A safer version would run
scripts in a container. Only use botato on code you are fine with it changing,
and commit before you run it, so `git diff` shows exactly what the agent did.

## Setup

Requires Python 3.13+ and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/kerokeroe/botato.git
cd botato
uv sync
cp .env.example .env    # then put your OpenRouter API key in .env
```

The agent uses [OpenRouter](https://openrouter.ai/) through the OpenAI Python
SDK, with the free model router (`openrouter/free`), so results can differ
from run to run.

## Usage

```bash
uv run main.py "what files are in the pkg directory?"
uv run main.py "Fix the bug: 3 + 7 * 2 shouldn't be 20." --verbose
```

`--verbose` also shows the prompt, the arguments of each tool call and the
total token usage.
`--yes` skips the approval questions, for runs where nobody is at the
keyboard. Only use it on code that is committed.

The sample project can be run on its own:

```bash
uv run calculator/main.py "3 + 7 * 2"
uv run calculator/tests.py
```

## Tests

```bash
uv run pytest -v
```

pytest tests in `tests/` cover all four tools: normal use, path-traversal
attempts (`../` and absolute paths), missing files, wrong file types, the
10,000-character limit, and that scripts run inside the working directory.
The tests that refuse a path also check that nothing outside the folder was
read, written or run. They don't call the model, so they need no API key.
GitHub Actions runs them, plus ruff lint and format checks, on every push.

## Project structure

```
main.py            CLI and agent loop
call_function.py   tool list for the LLM + runs the requested tool
prompt.py          system prompt
config.py          settings (file read limit)
functions/         the four tools and their schemas
calculator/        sample project the agent works on
tests/             pytest tests for the tools
```

## What I would add next

- A test for the 30-second script timeout (with a mocked `subprocess.run`)
- Running scripts in a container for real isolation
