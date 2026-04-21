import json
import pytest
from pathlib import Path

from src.analyzer import analyze_user_activity, _aggregate_by_repo, _is_owned_by
from src.models import Event


@pytest.fixture
def sample_events():
    fixture_path = Path(__file__).parent / 'fixtures' / 'sample_events.json'
    with open(fixture_path) as f:
        return json.load(f)


def test_full_analysis(sample_events):
    activities = analyze_user_activity('testuser', sample_events)

    assert len(activities) == 3
    assert 'testuser/my-repo' in activities
    assert 'other/external-repo' in activities

    assert activities['testuser/my-repo'].is_owned
    assert not activities['other/external-repo'].is_owned

    my_repo = activities['testuser/my-repo']
    assert my_repo.event_counts['PushEvent'] == 3
    assert my_repo.event_counts['IssueCommentEvent'] == 2
    assert my_repo.top_events[0] == ('PushEvent', 3)


def test_empty_events():
    activities = analyze_user_activity('testuser', [])
    assert len(activities) == 0


def test_aggregate_by_repo(sample_events):
    by_repo = _aggregate_by_repo(sample_events)

    assert len(by_repo) == 3
    assert len(by_repo['testuser/my-repo']) == 6
    assert len(by_repo['other/external-repo']) == 4


def test_ownership_detection():
    assert _is_owned_by('testuser', 'testuser/repo')
    assert not _is_owned_by('testuser', 'other/repo')
    assert _is_owned_by('TestUser', 'testuser/repo')  # case insensitive
    assert not _is_owned_by('testuser', 'invalid-format')
