import urllib.parse

import pytest
import requests
import responses as rsps_lib

from trello_card_creator.models import CardInput
from trello_card_creator.trello_client import TrelloAPIError, TrelloClient

_CARDS_URL = "https://api.trello.com/1/cards"
_API_KEY = "fake_api_key_abc123"
_API_TOKEN = "fake_api_token_xyz789"
_LIST_ID = "list_id_test"


def _client() -> TrelloClient:
    return TrelloClient(api_key=_API_KEY, api_token=_API_TOKEN)


def _card() -> CardInput:
    return CardInput(title="Test Card", due_date="2025-06-01T09:00:00")


# ---------------------------------------------------------------------------
# Happy path
# ---------------------------------------------------------------------------


@rsps_lib.activate
def test_successful_200_does_not_raise():
    rsps_lib.add(rsps_lib.POST, _CARDS_URL, json={"id": "card_abc"}, status=200)
    _client().create_card(_LIST_ID, _card())  # must not raise


# ---------------------------------------------------------------------------
# HTTP error responses
# ---------------------------------------------------------------------------


@rsps_lib.activate
def test_401_raises_trello_api_error():
    rsps_lib.add(rsps_lib.POST, _CARDS_URL, body="Unauthorized", status=401)
    with pytest.raises(TrelloAPIError) as exc_info:
        _client().create_card(_LIST_ID, _card())
    assert exc_info.value.status_code == 401
    assert "401" in str(exc_info.value)


@rsps_lib.activate
def test_500_raises_trello_api_error():
    rsps_lib.add(rsps_lib.POST, _CARDS_URL, body="Internal Server Error", status=500)
    with pytest.raises(TrelloAPIError) as exc_info:
        _client().create_card(_LIST_ID, _card())
    assert exc_info.value.status_code == 500


@rsps_lib.activate
def test_404_raises_trello_api_error():
    rsps_lib.add(rsps_lib.POST, _CARDS_URL, body="Not Found", status=404)
    with pytest.raises(TrelloAPIError):
        _client().create_card(_LIST_ID, _card())


# ---------------------------------------------------------------------------
# Network errors
# ---------------------------------------------------------------------------


@rsps_lib.activate
def test_timeout_raises_trello_api_error():
    rsps_lib.add(rsps_lib.POST, _CARDS_URL, body=requests.Timeout())
    with pytest.raises(TrelloAPIError) as exc_info:
        _client().create_card(_LIST_ID, _card())
    assert exc_info.value.status_code is None
    assert "timed out" in str(exc_info.value).lower()


@rsps_lib.activate
def test_connection_error_raises_trello_api_error():
    rsps_lib.add(rsps_lib.POST, _CARDS_URL, body=requests.ConnectionError("conn refused"))
    with pytest.raises(TrelloAPIError) as exc_info:
        _client().create_card(_LIST_ID, _card())
    assert exc_info.value.status_code is None


# ---------------------------------------------------------------------------
# Payload content
# ---------------------------------------------------------------------------


@rsps_lib.activate
def test_payload_contains_required_fields():
    rsps_lib.add(rsps_lib.POST, _CARDS_URL, json={}, status=200)
    card = _card()
    _client().create_card(_LIST_ID, card)

    req = rsps_lib.calls[-1].request
    body = urllib.parse.parse_qs(req.body)

    assert body["idList"] == [_LIST_ID]
    assert body["name"] == [card.title]
    assert body["due"] == [card.due_date]
    assert body["key"] == [_API_KEY]
    assert body["token"] == [_API_TOKEN]


# ---------------------------------------------------------------------------
# Secret safety
# ---------------------------------------------------------------------------


@rsps_lib.activate
def test_api_key_not_in_error_message():
    rsps_lib.add(rsps_lib.POST, _CARDS_URL, body="Unauthorized", status=401)
    with pytest.raises(TrelloAPIError) as exc_info:
        _client().create_card(_LIST_ID, _card())
    assert _API_KEY not in str(exc_info.value)


@rsps_lib.activate
def test_api_token_not_in_error_message():
    rsps_lib.add(rsps_lib.POST, _CARDS_URL, body="Unauthorized", status=401)
    with pytest.raises(TrelloAPIError) as exc_info:
        _client().create_card(_LIST_ID, _card())
    assert _API_TOKEN not in str(exc_info.value)
