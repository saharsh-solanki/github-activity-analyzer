import argparse
import logging
import sys

from src.github_client import GitHubClient, GitHubAPIError, RateLimitError, UserNotFoundError
from src.analyzer import analyze_user_activity
from src.formatter import format_as_text, format_as_json


def main():
    parser = argparse.ArgumentParser(description='Analyze GitHub user activity')
    parser.add_argument('--username', required=True, help='GitHub username')
    parser.add_argument('--format', choices=['text', 'json'], default='text')
    parser.add_argument('--verbose', action='store_true')
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    logger = logging.getLogger(__name__)

    try:
        client = GitHubClient()
        logger.info(f"Fetching events for {args.username}")

        events = client.get_user_events(args.username)
        if not events:
            print(f"No recent events found for '{args.username}'")
            print("Note: GitHub only shows public events from the last 90 days")
            return 0

        activities = analyze_user_activity(args.username, events)
        rate_limit = client.get_rate_limit_info()

        if args.format == 'json':
            output = format_as_json(args.username, activities, len(events), rate_limit)
        else:
            output = format_as_text(args.username, activities, len(events), rate_limit)

        print(output)
        return 0

    except UserNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except RateLimitError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 3
    except GitHubAPIError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 2
    except Exception as e:
        logger.exception("Unexpected error")
        print(f"Error: {e}", file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
