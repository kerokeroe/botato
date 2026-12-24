from functions.run_python_file import run_python_file


def test_runs_script_and_captures_stdout(tmp_path):
    (tmp_path / "hello.py").write_text('print("hello from script")')

    result = run_python_file(str(tmp_path), "hello.py")

    assert "STDOUT: hello from script" in result
    assert "exited with code" not in result


def test_passes_arguments(tmp_path):
    (tmp_path / "echo.py").write_text("import sys\nprint(sys.argv[1:])")

    result = run_python_file(str(tmp_path), "echo.py", ["3 + 5", "--flag"])

    assert "['3 + 5', '--flag']" in result


def test_reports_exit_code_and_stderr(tmp_path):
    (tmp_path / "fail.py").write_text(
        'import sys\nprint("oops", file=sys.stderr)\nsys.exit(2)'
    )

    result = run_python_file(str(tmp_path), "fail.py")

    assert "Process exited with code 2" in result
    assert "STDERR: oops" in result


def test_reports_no_output(tmp_path):
    (tmp_path / "quiet.py").write_text("x = 1")

    result = run_python_file(str(tmp_path), "quiet.py")

    assert "No output produced" in result


def test_runs_inside_working_directory(tmp_path):
    (tmp_path / "where.py").write_text("import os\nprint(os.getcwd())")

    result = run_python_file(str(tmp_path), "where.py")

    assert f"STDOUT: {tmp_path}\n" in result


def test_rejects_script_outside_working_dir(tmp_path):
    marker = tmp_path.parent / "ran.txt"
    (tmp_path.parent / "outside.py").write_text(
        f"open({str(marker)!r}, 'w').write('ran')"
    )

    result = run_python_file(str(tmp_path), "../outside.py")

    assert "outside" in result
    assert not marker.exists()


def test_rejects_non_python_file(tmp_path):
    (tmp_path / "notes.txt").write_text("print('should not run')")

    result = run_python_file(str(tmp_path), "notes.txt")

    assert "not a Python file" in result
    assert "should not run" not in result


def test_missing_file_returns_error(tmp_path):
    result = run_python_file(str(tmp_path), "nope.py")

    assert result.startswith("Error:")
    assert "does not exist" in result
