from unittest.mock import MagicMock

import pytest

from trello_card_creator.models import CardInput
from trello_card_creator.service import run_batch
from trello_card_creator.trello_client import TrelloAPIError


def _cards(*titles: str) -> list[CardInput]:
    return [CardInput(title=t, due_date=f"2025-06-01T09:00:00") for t in titles]


def _mock_client(side_effects: list | None = None) -> MagicMock:
    client = MagicMock()
    if side_effects is not None:
        client.create_card.side_effect = side_effects
    return client


# ---------------------------------------------------------------------------
# All-success path
# ---------------------------------------------------------------------------


def test_all_succeed_returns_all_success():
    cards = _cards("Alpha", "Beta")
    results = run_batch(cards, "list123", _mock_client(), verbose=False)

    assert len(results) == 2
    assert all(r.success for r in results)
    assert all(r.error is None for r in results)


def test_all_succeed_exit_code_is_zero():
    """Exit-code logic: any_failed = any(not r.success ...) must be False."""
    cards = _cards("A", "B", "C")
    results = run_batch(cards, "list123", _mock_client(), verbose=False)

    any_failed = any(not r.success for r in results)
    assert not any_failed


# ---------------------------------------------------------------------------
# Partial failure path
# ---------------------------------------------------------------------------


def test_one_card_fails_records_failure():
    cards = _cards("Good", "Bad")
    error = TrelloAPIError(400, "Bad Request")
    client = _mock_client(side_effects=[None, error])

    results = run_batch(cards, "list123", client, verbose=False)

    assert len(results) == 2
    assert results[0].success is True
    assert results[1].success is False
    assert "Bad Request" in (results[1].error or "")


def test_one_card_fails_other_cards_still_processed():
    cards = _cards("A", "B", "C")
    error = TrelloAPIError(500, "Server Error")
    client = _mock_client(side_effects=[None, error, None])

    results = run_batch(cards, "list123", client, verbose=False)

    assert len(results) == 3
    assert results[0].success is True
    assert results[1].success is False
    assert results[2].success is True


def test_all_cards_fail_exit_code_is_nonzero():
    cards = _cards("X", "Y")
    error = TrelloAPIError(401, "Unauthorized")
    client = _mock_client(side_effects=[error, error])

    results = run_batch(cards, "list123", client, verbose=False)

    any_failed = any(not r.success for r in results)
    assert any_failed


# ---------------------------------------------------------------------------
# Index ordering
# ---------------------------------------------------------------------------


def test_results_are_one_based_indexed():
    cards = _cards("First", "Second", "Third")
    results = run_batch(cards, "list123", _mock_client(), verbose=False)

    for expected_idx, result in enumerate(results, start=1):
        assert result.index == expected_idx


def test_result_titles_match_input_order():
    titles = ["Alpha", "Beta", "Gamma"]
    cards = _cards(*titles)
    results = run_batch(cards, "list123", _mock_client(), verbose=False)

    for result, title in zip(results, titles):
        assert result.title == title


# ---------------------------------------------------------------------------
# Verbose mode
# ---------------------------------------------------------------------------


def test_verbose_true_does_not_raise(capsys):
    cards = _cards("Verbose Card")
    run_batch(cards, "list123", _mock_client(), verbose=True)
    captured = capsys.readouterr()
    assert "Verbose Card" in captured.out


def test_verbose_true_failure_does_not_raise(capsys):
    cards = _cards("Will Fail")
    error = TrelloAPIError(503, "Service Unavailable")
    client = _mock_client(side_effects=[error])
    results = run_batch(cards, "list123", client, verbose=True)
    assert results[0].success is False
    captured = capsys.readouterr()
    assert len(captured.out) > 0
