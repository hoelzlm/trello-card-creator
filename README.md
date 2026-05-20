# Trello Card Creator

A command-line tool that creates Trello cards in bulk from a JSON file.

## Requirements

- Python 3.11+
- pip

## Installation

```bash
# Standard install
pip install -e .

# With dev dependencies (pytest, mocks)
pip install -e .[dev]
```

## Required Environment Variables

| Variable           | Description           |
| ------------------ | --------------------- |
| `TRELLO_API_KEY`   | Your Trello API key   |
| `TRELLO_API_TOKEN` | Your Trello API token |

Get both from the [Trello Power-Up admin page](https://trello.com/power-ups/admin): create or select a Power-Up, then find **API Key** and generate a **Token** from that page.

**Windows:**

```cmd
set TRELLO_API_KEY=your_api_key
set TRELLO_API_TOKEN=your_api_token
```

**Unix/macOS:**

```bash
export TRELLO_API_KEY=your_api_key
export TRELLO_API_TOKEN=your_api_token
```

## Input JSON Schema

The input file must be a JSON object with a `cards` array. Each card requires:

| Field      | Type   | Required | Description                 |
| ---------- | ------ | -------- | --------------------------- |
| `title`    | string | ✓        | Card title (non-empty)      |
| `due_date` | string | ✓        | Due date in ISO 8601 format |

**Example (`cards.json`):**

```json
{
  "cards": [
    { "title": "Prepare release notes", "due_date": "2026-06-10T16:00:00Z" },
    {
      "title": "Create sprint retrospective",
      "due_date": "2026-06-12T12:30:00Z"
    }
  ]
}
```

## CLI Usage

```
trello-card-creator --input FILE --list-id LIST_ID [--verbose]
```

| Argument            | Required | Description                                |
| ------------------- | -------- | ------------------------------------------ |
| `--input FILE`      | ✓        | Path to the JSON input file                |
| `--list-id LIST_ID` | ✓        | Trello list ID where cards will be created |
| `--verbose`         |          | Print per-card progress during processing  |

**Basic usage:**

```bash
trello-card-creator --input cards.json --list-id 64abc123def456789
```

**With verbose output:**

```bash
trello-card-creator --input cards.json --list-id 64abc123def456789 --verbose
```

## Exit Codes

| Code | Meaning                                                                                           |
| ---- | ------------------------------------------------------------------------------------------------- |
| `0`  | All cards created successfully                                                                    |
| `1`  | Configuration or input error (missing env vars, invalid JSON, validation failure, file not found) |
| `2`  | One or more cards failed to be created                                                            |

## Output Examples

**All cards succeeded:**

```
Processed: 2 | Succeeded: 2 | Failed: 0
```

**Partial failure:**

```
Processed: 2 | Succeeded: 1 | Failed: 1
Failed [2] "Create sprint retrospective": Unauthorized (HTTP 401)
```

**With `--verbose`:**

```
Validated 2 card(s) successfully.
[1/2] Creating card: 'Prepare release notes' ...
[1/2] ✓ Created successfully.
[2/2] Creating card: 'Create sprint retrospective' ...
[2/2] ✗ Failed (HTTP 401): Unauthorized
Processed: 2 | Succeeded: 1 | Failed: 1
Failed [2] "Create sprint retrospective": Unauthorized (HTTP 401)
```

## Running Tests

After installing dev dependencies:

```bash
pytest -v
```
