from .models import CardInput, CardResult
from .trello_client import TrelloAPIError, TrelloClient


def run_batch(
    cards: list[CardInput],
    list_id: str,
    client: TrelloClient,
    verbose: bool,
) -> list[CardResult]:
    results: list[CardResult] = []

    for i, card in enumerate(cards, start=1):
        if verbose:
            print(f"[{i}/{len(cards)}] Creating card: {card.title!r} ...")

        try:
            client.create_card(list_id, card)
            if verbose:
                print(f"[{i}/{len(cards)}] ✓ Created successfully.")
            results.append(CardResult(index=i, title=card.title, success=True, error=None))
        except TrelloAPIError as exc:
            status_info = f" (HTTP {exc.status_code})" if exc.status_code is not None else ""
            if verbose:
                print(f"[{i}/{len(cards)}] ✗ Failed{status_info}: {exc}")
            results.append(
                CardResult(index=i, title=card.title, success=False, error=str(exc))
            )

    return results
