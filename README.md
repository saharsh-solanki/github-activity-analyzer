# GitHub Activity Analyzer

Analyzes GitHub user activity by fetching public events and identifying patterns across repositories.

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python -m src.main --username torvalds
python -m src.main --username torvalds --format json
python -m src.main --username torvalds --verbose
```

## Example Output

```
GitHub Activity Analysis for: torvalds
Analyzed 97 recent events across 1 repositories

================================================

Repository: torvalds/linux (OWNED)
Top 3 Event Types:
  1. PushEvent: 95 occurrences
  2. DeleteEvent: 1 occurrences
  3. CreateEvent: 1 occurrences

================================================
Summary:
Total repositories: 1
Total events analyzed: 97
Rate limit remaining: 56/60 requests
```

## Limitations

- Fetches up to 100 most recent events (GitHub API limit per page)
- 60 requests/hour for unauthenticated access
- Ownership detection uses simple string matching (won't catch org-owned repos)
- Only shows events from last 90 days (GitHub API constraint)

## Testing

```bash
pytest tests/ -v
```

## License

MIT
