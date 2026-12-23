from functions.get_file_content import get_file_content
import config


def test_returns_file_contents(tmp_path):
    # arrange: create hello.txt inside tmp_path
    file = tmp_path / "hello.txt"
    file.write_text("hello world")

    # act: call get_file_content with the folder and the file name
    content = get_file_content(str(tmp_path), "hello.txt")
    # assert: the result equals what you wrote
    assert content == "hello world"


def test_rejects_relative_path_outside_working_dir(tmp_path):
    file = tmp_path.parent / "secret.txt"
    file.write_text("mega top secret")

    result = get_file_content(str(tmp_path), "../secret.txt")
    assert "outside" in result
    assert "mega top secret" not in result


def test_rejects_absolute_path_outside_working_dir(tmp_path):
    result = get_file_content(str(tmp_path), "/etc/passwd")

    assert "outside" in result
    assert "root:" not in result


def test_missing_file_returns_error(tmp_path):
    result = get_file_content(str(tmp_path), "nope.txt")
    assert result.startswith("Error:")
    assert "not found" in result


def test_directory_returns_error(tmp_path):
    (tmp_path / "pkg").mkdir()
    result = get_file_content(str(tmp_path), "pkg")
    assert result.startswith("Error:")
    assert "regular file" in result


def test_truncates_long_file(tmp_path):
    file = tmp_path / "long.txt"
    file.write_text("a" * (config.MAX_CHARS + 50))

    result = get_file_content(str(tmp_path), "long.txt")
    assert "truncated" in result
    assert result[:config.MAX_CHARS] == "a" * config.MAX_CHARS
    
