import pytest

from bulk_rename import apply_renames, main, plan_renames


def make(tmp_path, *names):
    for name in names:
        (tmp_path / name).write_text(name)


def test_pattern_numbering(tmp_path):
    make(tmp_path, "b.JPG", "a.jpg", "notes.txt")
    plan = plan_renames(tmp_path, pattern="img_{n:02}{ext}", lower=True, only=[".jpg"])
    assert [(o.name, n.name) for o, n in plan] == [("a.jpg", "img_01.jpg"), ("b.JPG", "img_02.jpg")]


def test_preview_does_not_change_files(tmp_path):
    make(tmp_path, "my file.txt")
    assert main([str(tmp_path), "--replace", " ", "_"]) == 0
    assert (tmp_path / "my file.txt").exists()


def test_apply_and_swap(tmp_path):
    make(tmp_path, "a.txt", "b.txt")
    plan = [(tmp_path / "a.txt", tmp_path / "b.txt"), (tmp_path / "b.txt", tmp_path / "a.txt")]
    apply_renames(plan)
    assert (tmp_path / "a.txt").read_text() == "b.txt"
    assert (tmp_path / "b.txt").read_text() == "a.txt"


def test_collision_is_refused(tmp_path):
    make(tmp_path, "a.txt", "b.txt")
    with pytest.raises(ValueError):
        plan_renames(tmp_path, pattern="same{ext}")


def test_existing_file_not_overwritten(tmp_path):
    make(tmp_path, "a b.txt", "a_b.txt")
    with pytest.raises(ValueError):
        plan_renames(tmp_path, replace=(" ", "_"))
