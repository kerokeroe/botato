import json
from types import SimpleNamespace

from call_function import call_function


def make_tool_call(name, args):
    return SimpleNamespace(
        id="call_1",
        function=SimpleNamespace(name=name, arguments=json.dumps(args)),
    )


def refuse(question):
    return False


def approve(question):
    return True


def must_not_ask(question):
    raise AssertionError(f"should not ask for approval: {question}")


def test_refused_write_does_not_run(tmp_path):
    tool_call = make_tool_call("write_file", {"file_path": "a.txt", "content": "hi"})

    result = call_function(tool_call, confirm=refuse, working_directory=str(tmp_path))

    assert result["role"] == "tool"
    assert result["tool_call_id"] == "call_1"
    assert "refused" in result["content"]
    assert not (tmp_path / "a.txt").exists()


def test_approved_write_runs(tmp_path):
    tool_call = make_tool_call("write_file", {"file_path": "a.txt", "content": "hi"})

    result = call_function(tool_call, confirm=approve, working_directory=str(tmp_path))

    assert "Successfully" in result["content"]
    assert (tmp_path / "a.txt").read_text() == "hi"


def test_refused_script_does_not_run(tmp_path):
    marker = tmp_path / "ran.txt"
    (tmp_path / "script.py").write_text(f"open({str(marker)!r}, 'w').write('ran')")
    tool_call = make_tool_call("run_python_file", {"file_path": "script.py"})

    result = call_function(tool_call, confirm=refuse, working_directory=str(tmp_path))

    assert "refused" in result["content"]
    assert not marker.exists()


def test_read_only_tools_do_not_ask(tmp_path):
    (tmp_path / "a.txt").write_text("hello")

    listing = call_function(
        make_tool_call("get_files_info", {"directory": "."}),
        confirm=must_not_ask,
        working_directory=str(tmp_path),
    )
    content = call_function(
        make_tool_call("get_file_content", {"file_path": "a.txt"}),
        confirm=must_not_ask,
        working_directory=str(tmp_path),
    )

    assert "a.txt" in listing["content"]
    assert content["content"] == "hello"


def test_unknown_function_returns_error(tmp_path):
    result = call_function(
        make_tool_call("delete_everything", {}),
        confirm=must_not_ask,
        working_directory=str(tmp_path),
    )

    assert "Unknown function" in result["content"]


def test_invalid_arguments_return_error_instead_of_crashing(tmp_path):
    tool_call = make_tool_call(
        "run_python_file", {"file_path": "x.py", "content": "oops"}
    )

    result = call_function(tool_call, confirm=approve, working_directory=str(tmp_path))

    assert result["role"] == "tool"
    assert "invalid arguments for run_python_file" in result["content"]
    assert "content" in result["content"]
