import requests

from .models import CardInput


class TrelloAPIError(Exception):
    def __init__(self, status_code: int | None, message: str) -> None:
        self.status_code = status_code
        super().__init__(message)


class TrelloClient:
    _BASE_URL = "https://api.trello.com/1"

    def __init__(self, api_key: str, api_token: str) -> None:
        self._api_key = api_key
        self._api_token = api_token

    def create_card(self, list_id: str, card: CardInput) -> None:
        payload = {
            "idList": list_id,
            "name": card.title,
            "due": card.due_date,
            "key": self._api_key,
            "token": self._api_token,
        }
        try:
            response = requests.post(
                f"{self._BASE_URL}/cards",
                data=payload,
                timeout=10,
            )
        except requests.Timeout:
            raise TrelloAPIError(None, "Request timed out while contacting Trello API.")
        except requests.ConnectionError as exc:
            raise TrelloAPIError(None, f"Network error contacting Trello API: {exc}")

        if not response.ok:
            raise TrelloAPIError(
                response.status_code,
                f"Trello API returned HTTP {response.status_code}: {response.text}",
            )
