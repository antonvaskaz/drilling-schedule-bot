import pytest

from bot.services.cells import build_plain_cells, cell_to_plain, validate_cells


def test_build_plain_cells_valid_contract() -> None:
    cells = build_plain_cells(["a", "b", "c", "d", "e", "f"])

    assert len(cells) == 6
    assert cells[0]["bg"] is None
    assert cells[0]["runs"][0]["text"] == "a"
    assert cell_to_plain(cells[1]) == "b"


def test_validate_cells_rejects_wrong_length() -> None:
    with pytest.raises(ValueError, match="exactly 6"):
        validate_cells(build_plain_cells(["a", "b", "c", "d", "e", "f"])[:5])


def test_validate_cells_normalizes_runs() -> None:
    cells = build_plain_cells(["a", "b", "c", "d", "e", "f"])
    cells[0]["runs"][0].pop("bold")

    validated = validate_cells(cells)

    assert validated[0]["runs"][0]["bold"] is False

