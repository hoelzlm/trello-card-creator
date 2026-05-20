# AGENTS.md

Instructions for AI coding agents working in this repository.

## Project Scope

- Build and maintain a command-line app that creates Trello cards from JSON input.
- Prefer small, composable modules: CLI argument parsing, JSON validation, Trello API client, and execution/reporting.

## Current Repository State

- Repository is currently empty (initial setup stage).
- When scaffolding, keep the first implementation minimal and easy to run locally.

## Expected Behavior

- Treat JSON input as untrusted. Validate required fields before making API calls.
- Fail fast with clear, actionable error messages for malformed JSON, missing fields, auth errors, and network failures.
- Never log or print secrets (API keys, tokens) in terminal output.
- Make network behavior explicit: timeouts, retries (if added), and non-zero exit codes on failure.

## CLI Conventions

- Support reading JSON from either a file path argument or stdin.
- Return exit code `0` on success and non-zero on any failed card creation.
- Print a concise success/failure summary suitable for automation.

## Trello Integration Conventions

- Use environment variables for Trello credentials and IDs (for example: key, token, default board/list).
- Centralize Trello API calls in one module so request logic is not duplicated.
- Map input fields to Trello payload fields deterministically; do not silently drop unknown required fields.

## Testing Priorities

- Unit-test JSON validation and payload mapping first.
- Add integration-style tests for API client behavior using mocks/stubs (not live credentials).
- Include at least one CLI-level test for stdin mode and file-path mode.

## Documentation Expectations

- Keep README focused on: setup, required env vars, input JSON schema/examples, and CLI usage.
- If architecture grows, add dedicated docs and link them here instead of duplicating details.

## Out of Scope

- Do not build GUI or web UI unless explicitly requested.
- Do not introduce persistent storage unless explicitly requested.
