import os

from functions.paths import resolve_in_working_dir


def test_resolves_path_inside(tmp_path):
    result = resolve_in_working_dir(str(tmp_path), "pkg/a.txt")

    assert result == os.path.join(str(tmp_path), "pkg", "a.txt")


def test_dot_is_the_working_dir_itself(tmp_path):
    assert resolve_in_working_dir(str(tmp_path), ".") == str(tmp_path)


def test_cleans_up_dots_that_stay_inside(tmp_path):
    result = resolve_in_working_dir(str(tmp_path), "pkg/../a.txt")

    assert result == os.path.join(str(tmp_path), "a.txt")


def test_rejects_parent_directory(tmp_path):
    assert resolve_in_working_dir(str(tmp_path), "../a.txt") is None


def test_rejects_absolute_path_outside(tmp_path):
    assert resolve_in_working_dir(str(tmp_path), "/etc/passwd") is None


def test_rejects_sibling_folder_with_same_name_prefix(tmp_path):
    # "work_evil" starts with the same letters as "work".
    # A simple startswith() check would wrongly allow it; commonpath does not.
    work = tmp_path / "work"
    work.mkdir()

    assert resolve_in_working_dir(str(work), "../work_evil/a.txt") is None
