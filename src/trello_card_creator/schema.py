from datetime import datetime

from .models import CardInput


class ValidationError(Exception):
    pass


def validate(data: object) -> list[CardInput]:
    if not isinstance(data, dict) or "cards" not in data:
        raise ValidationError("Root JSON must be an object with a 'cards' key.")

    cards_raw = data["cards"]
    if not isinstance(cards_raw, list) or len(cards_raw) == 0:
        raise ValidationError("'cards' must be a non-empty list.")

    result: list[CardInput] = []
    for i, card in enumerate(cards_raw, start=1):
        if not isinstance(card, dict):
            raise ValidationError(f"Card {i}: must be a JSON object.")

        title = card.get("title")
        if not isinstance(title, str) or not title.strip():
            raise ValidationError(f"Card {i}: 'title' must be a non-empty string.")

        due_date = card.get("due_date")
        if not isinstance(due_date, str):
            raise ValidationError(f"Card {i}: 'due_date' must be a string.")

        try:
            datetime.fromisoformat(due_date)
        except ValueError:
            raise ValidationError(
                f"Card {i}: 'due_date' is not a valid ISO 8601 datetime string: {due_date!r}."
            )

        result.append(CardInput(title=title.strip(), due_date=due_date))

    return result
