from functions.get_files_info import get_files_info


def test_lists_files(tmp_path):
    file = tmp_path / "a.txt"
    file.write_text("hello")
    (tmp_path / "sub").mkdir()

    result = get_files_info(str(tmp_path), ".")
    assert "- a.txt: file_size=5 bytes, is_dir=False" in result
    assert "- sub:" in result
    assert "is_dir=True" in result
    assert result.index("a.txt") < result.index("sub")


def test_lists_working_dir_when_directory_omitted(tmp_path):
    file = tmp_path / "a.txt"
    file.write_text("hello number two")

    result = get_files_info(str(tmp_path))

    assert "- a.txt: file_size=16 bytes, is_dir=False" in result


def test_rejects_relative_path_outside_working_dir(tmp_path):
    (tmp_path.parent / "secret_dir").mkdir(exist_ok=True)

    result = get_files_info(str(tmp_path), "../secret_dir")

    assert result.startswith("Error:")
    assert "outside" in result


def test_rejects_absolute_path_outside_working_dir(tmp_path):
    result = get_files_info(str(tmp_path), "/etc")

    assert result.startswith("Error:")
    assert "outside" in result
    assert "passwd" not in result


def test_file_instead_of_directory_returns_error(tmp_path):
    (tmp_path / "a.txt").write_text("hello")

    result = get_files_info(str(tmp_path), "a.txt")

    assert result.startswith("Error:")
    assert "not a directory" in result
