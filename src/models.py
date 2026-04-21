from dataclasses import dataclass, asdict
from typing import Dict, List, Tuple


@dataclass(frozen=True)
class Event:
    type: str
    repo_name: str
    created_at: str
    actor: str


@dataclass
class RepoActivity:
    repo_name: str
    is_owned: bool
    event_counts: Dict[str, int]
    top_events: List[Tuple[str, int]]

    def to_dict(self) -> Dict:
        return asdict(self)
