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

## Evaluation

Unit tests check the tools. To check the agent itself, `evals/` plants known
bugs in a copy of the calculator and measures whether botato can fix them.

```bash
uv run evals/run_evals.py --dry-run   # check that every planted bug breaks the tests
uv run evals/run_evals.py             # run the agent on each bug (uses API requests)
```

For each bug in `evals/bugs.py`, the runner:

1. copies `calculator/` to a temporary folder and plants the bug;
2. skips the bug if the calculator's tests still pass (a bug the tests can't
   see would count as "fixed" for free);
3. runs botato with `--yes` and the same task every time, which never names
   the bug: *"The calculator's tests are failing (run tests.py to see them).
   Find and fix the bug in the calculator code."*;
4. scores it: **fixed** if the tests pass afterwards. Editing `tests.py` counts
   as a failure, and API outages are reported but not scored.

First results (one run per bug, `openrouter/free`, December 2026):

| Planted bug | Change | Result | Seconds | Tool calls |
|---|---|---|---|---|
| `subtraction_reversed` | `a - b` → `b - a` | fixed | 54 | 11 |
| `multiply_is_power` | `a * b` → `a**b` | fixed | 20 | 10 |
| `plus_precedence` | `+` gets higher precedence than `*` | fixed | 94 | 9 |
| `right_associative` | `>=` → `>` in the precedence check | fixed | 60 | 13 |
| `operand_check_off_by_one` | `< 2` → `< 1` in the operand check | not run yet (daily API limit) | | |
| `integer_division` | `/` → `//` | skipped: the tests can't see it | | |

**4 of 4 scored bugs fixed.** This is a small sample: every bug ran once, on a
free model router that can pick a different model each time, so a second run
could give different results.

What the eval found besides the score:

- **Two robustness bugs in botato.** One rate-limit error from the API crashed
  the agent, and so did a tool call with an argument the tool doesn't have.
  Both are fixed and tested: API errors are retried with backoff (10, 30, 60 s),
  and invalid arguments go back to the model as an error it can correct.
- **A gap in the calculator's own tests.** They only divide numbers that divide
  evenly, so integer division (`//`) passes them.

## Project structure

```
main.py            CLI and agent loop
call_function.py   tool list for the LLM + runs the requested tool
prompt.py          system prompt
config.py          settings (file read limit)
functions/         the four tools and their schemas
calculator/        sample project the agent works on
tests/             pytest tests for the tools
evals/             planted bugs and the eval runner
```

## What I would add next

- Run each planted bug several times and report a pass rate, and add more bugs
- Stop retrying at once when the API reports a daily (not per-minute) limit
- A test for the 30-second script timeout (with a mocked `subprocess.run`)
- Running scripts in a container for real isolation
