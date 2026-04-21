import logging
from collections import defaultdict, Counter
from typing import Dict, List, Tuple

from src.models import Event, RepoActivity

logger = logging.getLogger(__name__)


def analyze_user_activity(username: str, events: List[Dict]) -> Dict[str, RepoActivity]:
    if not events:
        return {}

    events_by_repo = _aggregate_by_repo(events)

    activities = {}
    for repo_name, repo_events in events_by_repo.items():
        event_counts = Counter(e.type for e in repo_events)
        activities[repo_name] = RepoActivity(
            repo_name=repo_name,
            is_owned=_is_owned_by(username, repo_name),
            event_counts=dict(event_counts),
            top_events=event_counts.most_common(3)
        )

    logger.info(f"Analyzed {len(events)} events across {len(activities)} repos")
    return activities


def _aggregate_by_repo(events: List[Dict]) -> Dict[str, List[Event]]:
    by_repo = defaultdict(list)
    for e in events:
        try:
            event = Event(
                type=e.get('type', 'UnknownEvent'),
                repo_name=e.get('repo', {}).get('name', 'unknown'),
                created_at=e.get('created_at', ''),
                actor=e.get('actor', {}).get('login', 'unknown')
            )
            by_repo[event.repo_name].append(event)
        except Exception:
            continue
    return by_repo


def _is_owned_by(username: str, repo_name: str) -> bool:
    try:
        owner = repo_name.split('/')[0]
        return owner.lower() == username.lower()
    except:
        return False
