import subprocess
import sys
from pathlib import Path

import ex5

HERE = Path(__file__).resolve().parent


def test_render_titles_joins_cards_with_comma_space():
    assert ex5.render_titles(["a", "b"]) == "a, b"


def test_render_titles_of_a_single_card_is_itself():
    assert ex5.render_titles(["only"]) == "only"


def test_render_titles_of_empty_list_is_empty_string():
    assert ex5.render_titles([]) == ""


def test_importing_the_module_prints_nothing():
    result = subprocess.run(
        [sys.executable, "-c", "import ex5"],
        capture_output=True,
        text=True,
        cwd=str(HERE),
    )
    assert result.returncode == 0
    assert result.stdout == ""


def test_running_the_file_directly_prints_the_guarded_line():
    result = subprocess.run(
        [sys.executable, str(HERE / "ex5.py")],
        capture_output=True,
        text=True,
        cwd=str(HERE),
    )
    assert result.returncode == 0
    assert result.stdout.strip() == "titles: a, b"
