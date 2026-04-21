from dataclasses import dataclass
from typing import Dict, List, Tuple


@dataclass(frozen=True)
class Event:
    type: str
    repo_name: str


@dataclass
class RepoActivity:
    repo_name: str
    is_owned: bool
    event_counts: Dict[str, int]
    top_events: List[Tuple[str, int]]
