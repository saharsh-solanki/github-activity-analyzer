import json
from typing import Dict, Optional

from src.models import RepoActivity


def format_as_text(username: str, activities: Dict[str, RepoActivity],
                   total_events: int, rate_limit_info: Optional[Dict] = None) -> str:
    if not activities:
        return f"No recent public events found for user '{username}'"

    lines = [
        f"GitHub Activity Analysis for: {username}",
        f"Analyzed {total_events} recent events across {len(activities)} repositories",
        "",
        "=" * 48,
        ""
    ]

    sorted_repos = sorted(activities.items(),
                         key=lambda x: sum(x[1].event_counts.values()),
                         reverse=True)

    for repo_name, activity in sorted_repos:
        lines.append(f"Repository: {repo_name}{' (OWNED)' if activity.is_owned else ''}")
        lines.append("Top 3 Event Types:")
        for i, (event_type, count) in enumerate(activity.top_events, 1):
            lines.append(f"  {i}. {event_type}: {count} occurrences")
        lines.append("")

    lines.extend([
        "=" * 48,
        "Summary:",
        f"Total repositories: {len(activities)}",
        f"Total events analyzed: {total_events}"
    ])

    if rate_limit_info and rate_limit_info.get('remaining'):
        lines.append(f"Rate limit remaining: {rate_limit_info['remaining']}/60 requests")

    return "\n".join(lines)


def format_as_json(username: str, activities: Dict[str, RepoActivity],
                   total_events: int, rate_limit_info: Optional[Dict] = None) -> str:
    repos = []
    for name, activity in activities.items():
        repos.append({
            'name': name,
            'is_owned': activity.is_owned,
            'total_events': sum(activity.event_counts.values()),
            'top_events': [{'type': t, 'count': c} for t, c in activity.top_events],
            'all_events': activity.event_counts
        })

    repos.sort(key=lambda x: x['total_events'], reverse=True)

    result = {
        'username': username,
        'total_events': total_events,
        'total_repos': len(activities),
        'repositories': repos
    }

    if rate_limit_info:
        result['rate_limit'] = rate_limit_info

    return json.dumps(result, indent=2)
