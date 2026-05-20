import json
import sys
from unittest.mock import MagicMock, patch

import pytest

from trello_card_creator.cli import main
from trello_card_creator.trello_client import TrelloAPIError

_VALID_PAYLOAD = {
    "cards": [{"title": "Test Card", "due_date": "2025-06-01T09:00:00"}]
}

_MULTI_CARD_PAYLOAD = {
    "cards": [
        {"title": "Card One", "due_date": "2025-06-01T09:00:00"},
        {"title": "Card Two", "due_date": "2025-06-02T09:00:00"},
    ]
}


def _set_env(monkeypatch):
    monkeypatch.setenv("TRELLO_API_KEY", "test_key")
    monkeypatch.setenv("TRELLO_API_TOKEN", "test_token")


def _clear_env(monkeypatch):
    monkeypatch.delenv("TRELLO_API_KEY", raising=False)
    monkeypatch.delenv("TRELLO_API_TOKEN", raising=False)


# ---------------------------------------------------------------------------
# --help
# ---------------------------------------------------------------------------


def test_help_exits_0(capsys, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["trello-card-creator", "--help"])
    with pytest.raises(SystemExit) as exc_info:
        main()
    assert exc_info.value.code == 0
    captured = capsys.readouterr()
    assert "TRELLO_API_KEY" in captured.out
    assert "TRELLO_API_TOKEN" in captured.out


# ---------------------------------------------------------------------------
# Missing required arguments
# ---------------------------------------------------------------------------


def test_missing_input_flag_exits_nonzero(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["trello-card-creator", "--list-id", "list123"])
    with pytest.raises(SystemExit) as exc_info:
        main()
    assert exc_info.value.code != 0


def test_missing_list_id_flag_exits_nonzero(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["trello-card-creator", "--input", "cards.json"])
    with pytest.raises(SystemExit) as exc_info:
        main()
    assert exc_info.value.code != 0


# ---------------------------------------------------------------------------
# Environment variable errors
# ---------------------------------------------------------------------------


def test_missing_api_key_exits_1(tmp_path, monkeypatch):
    f = tmp_path / "cards.json"
    f.write_text(json.dumps(_VALID_PAYLOAD))
    monkeypatch.delenv("TRELLO_API_KEY", raising=False)
    monkeypatch.setenv("TRELLO_API_TOKEN", "some_token")
    monkeypatch.setattr(sys, "argv", ["trello-card-creator", "--input", str(f), "--list-id", "list123"])
    with pytest.raises(SystemExit) as exc_info:
        main()
    assert exc_info.value.code == 1


def test_missing_api_token_exits_1(tmp_path, monkeypatch):
    f = tmp_path / "cards.json"
    f.write_text(json.dumps(_VALID_PAYLOAD))
    monkeypatch.setenv("TRELLO_API_KEY", "some_key")
    monkeypatch.delenv("TRELLO_API_TOKEN", raising=False)
    monkeypatch.setattr(sys, "argv", ["trello-card-creator", "--input", str(f), "--list-id", "list123"])
    with pytest.raises(SystemExit) as exc_info:
        main()
    assert exc_info.value.code == 1


def test_both_env_vars_missing_exits_1(tmp_path, monkeypatch):
    f = tmp_path / "cards.json"
    f.write_text(json.dumps(_VALID_PAYLOAD))
    _clear_env(monkeypatch)
    monkeypatch.setattr(sys, "argv", ["trello-card-creator", "--input", str(f), "--list-id", "list123"])
    with pytest.raises(SystemExit) as exc_info:
        main()
    assert exc_info.value.code == 1


# ---------------------------------------------------------------------------
# File errors
# ---------------------------------------------------------------------------


def test_nonexistent_file_exits_1(monkeypatch):
    _set_env(monkeypatch)
    monkeypatch.setattr(
        sys, "argv",
        ["trello-card-creator", "--input", "definitely_does_not_exist_xyz.json", "--list-id", "list123"],
    )
    with pytest.raises(SystemExit) as exc_info:
        main()
    assert exc_info.value.code == 1


def test_invalid_json_exits_1(tmp_path, monkeypatch):
    f = tmp_path / "bad.json"
    f.write_text("{this is not valid json")
    _set_env(monkeypatch)
    monkeypatch.setattr(sys, "argv", ["trello-card-creator", "--input", str(f), "--list-id", "list123"])
    with pytest.raises(SystemExit) as exc_info:
        main()
    assert exc_info.value.code == 1


def test_invalid_schema_exits_1(tmp_path, monkeypatch):
    f = tmp_path / "no_cards.json"
    f.write_text(json.dumps({"wrong_key": []}))
    _set_env(monkeypatch)
    monkeypatch.setattr(sys, "argv", ["trello-card-creator", "--input", str(f), "--list-id", "list123"])
    with pytest.raises(SystemExit) as exc_info:
        main()
    assert exc_info.value.code == 1


# ---------------------------------------------------------------------------
# Successful run
# ---------------------------------------------------------------------------


def test_valid_json_all_succeed_exits_0(tmp_path, monkeypatch):
    f = tmp_path / "cards.json"
    f.write_text(json.dumps(_VALID_PAYLOAD))
    _set_env(monkeypatch)
    monkeypatch.setattr(sys, "argv", ["trello-card-creator", "--input", str(f), "--list-id", "list123"])
    with patch("trello_card_creator.cli.TrelloClient") as mock_cls:
        mock_cls.return_value.create_card.return_value = None
        with pytest.raises(SystemExit) as exc_info:
            main()
    assert exc_info.value.code == 0


# ---------------------------------------------------------------------------
# All-failure run
# ---------------------------------------------------------------------------


def test_all_cards_fail_exits_2(tmp_path, monkeypatch):
    f = tmp_path / "cards.json"
    f.write_text(json.dumps(_MULTI_CARD_PAYLOAD))
    _set_env(monkeypatch)
    monkeypatch.setattr(sys, "argv", ["trello-card-creator", "--input", str(f), "--list-id", "list123"])
    with patch("trello_card_creator.cli.TrelloClient") as mock_cls:
        mock_cls.return_value.create_card.side_effect = TrelloAPIError(500, "Server Error")
        with pytest.raises(SystemExit) as exc_info:
            main()
    assert exc_info.value.code == 2


# ---------------------------------------------------------------------------
# --verbose flag
# ---------------------------------------------------------------------------


def test_verbose_flag_produces_extra_output(tmp_path, monkeypatch, capsys):
    f = tmp_path / "cards.json"
    f.write_text(json.dumps(_VALID_PAYLOAD))
    _set_env(monkeypatch)
    monkeypatch.setattr(
        sys, "argv",
        ["trello-card-creator", "--input", str(f), "--list-id", "list123", "--verbose"],
    )
    with patch("trello_card_creator.cli.TrelloClient") as mock_cls:
        mock_cls.return_value.create_card.return_value = None
        with pytest.raises(SystemExit) as exc_info:
            main()
    assert exc_info.value.code == 0
    captured = capsys.readouterr()
    # verbose mode prints validation confirmation AND per-card progress
    assert "Validated" in captured.out or "Creating card" in captured.out


def test_non_verbose_output_is_minimal(tmp_path, monkeypatch, capsys):
    f = tmp_path / "cards.json"
    f.write_text(json.dumps(_VALID_PAYLOAD))
    _set_env(monkeypatch)
    monkeypatch.setattr(sys, "argv", ["trello-card-creator", "--input", str(f), "--list-id", "list123"])
    with patch("trello_card_creator.cli.TrelloClient") as mock_cls:
        mock_cls.return_value.create_card.return_value = None
        with pytest.raises(SystemExit) as exc_info:
            main()
    assert exc_info.value.code == 0
    captured = capsys.readouterr()
    # non-verbose should still print the summary line
    assert "Processed" in captured.out
    # but NOT the per-card progress messages
    assert "Creating card" not in captured.out
