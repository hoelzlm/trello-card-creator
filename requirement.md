# Technical Requirements: Trello Card Creator CLI (Python)

## 1. Objective

Build a Python command-line application that reads a local JSON file and creates Trello cards in a specified Trello list using the Trello REST API.

## 2. Scope

### In Scope (v1)

- Batch card creation from a single JSON file.
- Strict JSON schema validation before API calls.
- Trello authentication via environment variables only.
- Target list selection via required CLI argument `--list-id`.
- Continue processing on per-card failures and print final summary.
- Human-readable output with optional verbose mode.

### Out of Scope (v1)

- Retry logic.
- GUI/web application.
- Input formats other than JSON.
- Persistent local database/storage.

## 3. Runtime and Packaging Requirements

- Python version: 3.11+.
- Packaging tool: `pyproject.toml` with installable console script entrypoint.
- Operating systems: Windows, macOS, Linux.
- Dependency policy: minimal dependencies, pinned major versions.

## 4. CLI Contract

## 4.1 Command

`trello-card-creator --input <path-to-json> --list-id <trello-list-id> [--verbose]`

## 4.2 Arguments

- `--input` (required): path to local JSON file.
- `--list-id` (required): Trello list ID where cards are created.
- `--verbose` (optional): print detailed processing logs.

## 4.3 Help Output

`--help` must include:

- Description and purpose.
- Required environment variables.
- JSON format expectations.
- Example usage.

## 5. Configuration and Secrets

## 5.1 Required Environment Variables

- `TRELLO_API_KEY`
- `TRELLO_API_TOKEN`

## 5.2 Secret Handling

- Secrets must never be printed in logs or errors.
- Errors may mention missing variable names but not values.

## 6. Input Data Contract

## 6.1 JSON Structure (v1)

Top-level object:

- `cards`: array of card objects.

Card object required fields:

- `title`: non-empty string.
- `due_date`: ISO 8601 date-time string.

Card object optional fields (allowed in v1):

- None required for implementation.

Unknown fields policy:

- Unknown fields are allowed but ignored in v1.

## 6.2 Example Input

```json
{
  "cards": [
    {
      "title": "Prepare release notes",
      "due_date": "2026-06-10T16:00:00Z"
    },
    {
      "title": "Create sprint retrospective",
      "due_date": "2026-06-12T12:30:00Z"
    }
  ]
}
```

## 6.3 Validation Rules

Validation happens before any API call:

- Input file must exist and be readable.
- Input must be valid JSON.
- Root must be an object containing `cards` array.
- `cards` must contain at least one item.
- Each card must contain:
  - `title`: string with length >= 1 after trim.
  - `due_date`: valid ISO 8601 date-time.

If validation fails, no Trello requests are executed.

## 7. Trello API Requirements

## 7.1 Endpoint

Use Trello card creation endpoint:

- Method: POST
- URL: `https://api.trello.com/1/cards`

## 7.2 Request Mapping

For each card:

- `idList` = CLI `--list-id`
- `name` = input `title`
- `due` = input `due_date`
- `key` = `TRELLO_API_KEY`
- `token` = `TRELLO_API_TOKEN`

## 7.3 Networking

- HTTP timeout per request: 10 seconds.
- No retries in v1.

## 8. Processing Behavior

## 8.1 Execution Flow

1. Parse CLI args.
2. Validate environment variables.
3. Load and validate JSON.
4. For each card in order:
   - Attempt Trello card creation.
   - Capture success/failure result.
5. Print summary.
6. Exit with correct exit code.

## 8.2 Failure Strategy

- Card-level API failure does not stop batch processing.
- Process continues with remaining cards.
- Final status is non-zero if any card failed.

## 9. Output Requirements

## 9.1 Standard Output

Human-readable summary must include:

- Total cards processed.
- Number succeeded.
- Number failed.
- Per-failure reason with card index (1-based) and title.

Example summary:

- `Processed: 5 | Succeeded: 4 | Failed: 1`
- `Failed [2] "Create sprint retrospective": 401 Unauthorized`

## 9.2 Verbose Output

With `--verbose`, also print:

- Validation stage details.
- Per-card API attempt start/end.
- HTTP status for each response.

Verbose output must not reveal credentials.

## 10. Exit Codes

- `0`: all cards created successfully.
- `1`: validation/configuration error (input, args, env vars).
- `2`: partial or complete API creation failure after valid startup.

## 11. Error Handling Requirements

- All errors must be actionable.
- Error messages must identify where possible:
  - failing stage (args/env/validation/api),
  - failing card index/title for card-level issues.
- Unhandled exceptions must be converted to user-friendly errors and non-zero exit.

## 12. Suggested Module Design

- `cli.py`: argparse parsing and app entrypoint.
- `config.py`: environment variable loading/validation.
- `schema.py`: JSON schema and validation logic.
- `models.py`: typed structures for input/result records.
- `trello_client.py`: Trello API interactions.
- `service.py`: orchestration of validation + batch creation.
- `reporting.py`: summary and verbose output formatting.

## 13. Logging and Observability

- Default mode prints concise operational messages.
- Verbose mode prints diagnostic flow.
- No secret values in logs.

## 14. Test Requirements

## 14.1 Unit Tests

- JSON validation success/failure cases.
- ISO 8601 date parsing validation.
- Request payload mapping (`title` -> `name`, `due_date` -> `due`).
- Exit code behavior.

## 14.2 Integration-Style Tests (mocked HTTP)

- Full happy path with multiple cards.
- Partial failure behavior (continue processing).
- Authentication missing.
- API returns 4xx/5xx handling.

## 14.3 CLI Tests

- `--help` output.
- Required argument enforcement.
- `--verbose` output switch.

## 15. Definition of Done

All are required:

- CLI command works per contract.
- Validation blocks invalid input before API calls.
- Batch processing continues on per-card failure.
- Exit code contract implemented exactly.
- Summary output matches requirements.
- Tests implemented and passing.
- README includes setup, env vars, JSON example, and usage.

## 16. Implementation Backlog (Ready-to-Start)

1. Create project scaffold with package entrypoint.
2. Implement CLI arg parsing.
3. Implement env var config loader.
4. Implement JSON schema and validator.
5. Implement Trello client for POST /1/cards.
6. Implement batch orchestration service.
7. Implement summary/verbose reporter.
8. Implement exit code mapping.
9. Add unit tests and mocked integration tests.
10. Write README with quick start.
