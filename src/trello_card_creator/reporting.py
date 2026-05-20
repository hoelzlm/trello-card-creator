from .models import CardInput, CardResult


def print_summary(results: list[CardResult]) -> None:
    total = len(results)
    succeeded = sum(1 for r in results if r.success)
    failed = total - succeeded

    print(f"Processed: {total} | Succeeded: {succeeded} | Failed: {failed}")

    for r in results:
        if not r.success:
            print(f'Failed [{r.index}] "{r.title}": {r.error}')


def print_verbose_validation(cards: list[CardInput]) -> None:
    print(f"Validated {len(cards)} card(s) successfully.")
