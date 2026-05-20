import argparse
import json
import sys
from pathlib import Path

from .config import ConfigError, load_config
from .reporting import print_summary, print_verbose_validation
from .schema import ValidationError, validate
from .service import run_batch
from .trello_client import TrelloClient

_DESCRIPTION = """\
Trello Card Creator — create Trello cards in bulk from a JSON file.

Required environment variables:
  TRELLO_API_KEY    Your Trello API key
  TRELLO_API_TOKEN  Your Trello API token

Input JSON format:
  {
    "cards": [
      {"title": "My Card", "due_date": "2025-06-01T09:00:00Z"},
      ...
    ]
  }

Example usage:
  trello-card-creator --input cards.json --list-id <LIST_ID>
  trello-card-creator --input cards.json --list-id <LIST_ID> --verbose
"""


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trello-card-creator",
        description=_DESCRIPTION,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--input", required=True, metavar="FILE", help="Path to JSON input file.")
    parser.add_argument("--list-id", required=True, metavar="LIST_ID", help="Trello list ID.")
    parser.add_argument("--verbose", action="store_true", help="Print per-card progress.")
    return parser


def main() -> None:
    parser = _build_parser()
    args = parser.parse_args()

    try:
        config = load_config()
    except ConfigError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        sys.exit(1)

    input_path = Path(args.input)
    try:
        raw_text = input_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        print(f"Error: File not found: {input_path}", file=sys.stderr)
        sys.exit(1)
    except OSError as exc:
        print(f"Error reading file {input_path}: {exc}", file=sys.stderr)
        sys.exit(1)

    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        print(f"Error: Invalid JSON in {input_path}: {exc}", file=sys.stderr)
        sys.exit(1)

    try:
        cards = validate(data)
    except ValidationError as exc:
        print(f"Validation error: {exc}", file=sys.stderr)
        sys.exit(1)

    if args.verbose:
        print_verbose_validation(cards)

    client = TrelloClient(api_key=config.api_key, api_token=config.api_token)

    try:
        results = run_batch(cards, list_id=args.list_id, client=client, verbose=args.verbose)
    except Exception as exc:
        print(f"Unexpected error during batch processing: {exc}", file=sys.stderr)
        sys.exit(1)

    print_summary(results)

    any_failed = any(not r.success for r in results)
    sys.exit(2 if any_failed else 0)
