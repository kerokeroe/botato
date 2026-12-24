from functions.write_files import write_file


def test_writes_new_file(tmp_path):
    result = write_file(str(tmp_path), "a.txt", "hello")

    assert "Successfully" in result
    assert "5 characters written" in result
    assert (tmp_path / "a.txt").read_text() == "hello"


def test_overwrites_existing_file(tmp_path):
    (tmp_path / "a.txt").write_text("old content")

    write_file(str(tmp_path), "a.txt", "new")

    assert (tmp_path / "a.txt").read_text() == "new"


def test_creates_missing_folders(tmp_path):
    result = write_file(str(tmp_path), "pkg/sub/a.txt", "hello")

    assert "Successfully" in result
    assert (tmp_path / "pkg" / "sub" / "a.txt").read_text() == "hello"


def test_rejects_relative_path_outside_working_dir(tmp_path):
    result = write_file(str(tmp_path), "../evil.txt", "bad")

    assert "outside" in result
    assert not (tmp_path.parent / "evil.txt").exists()


def test_rejects_absolute_path_outside_working_dir(tmp_path):
    target = tmp_path.parent / "evil_abs.txt"

    result = write_file(str(tmp_path), str(target), "bad")

    assert "outside" in result
    assert not target.exists()


def test_rejects_directory_as_target(tmp_path):
    (tmp_path / "pkg").mkdir()

    result = write_file(str(tmp_path), "pkg", "hello")

    assert "is a directory" in result
    assert (tmp_path / "pkg").is_dir()
