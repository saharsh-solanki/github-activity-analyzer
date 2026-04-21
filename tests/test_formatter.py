import json
import pytest

from src.formatter import format_as_text, format_as_json
from src.models import RepoActivity


@pytest.fixture
def sample_activities():
    return {
        'user/repo1': RepoActivity(
            repo_name='user/repo1',
            is_owned=True,
            event_counts={'PushEvent': 10, 'IssueCommentEvent': 5},
            top_events=[('PushEvent', 10), ('IssueCommentEvent', 5)]
        ),
        'other/repo2': RepoActivity(
            repo_name='other/repo2',
            is_owned=False,
            event_counts={'PullRequestEvent': 3, 'WatchEvent': 1},
            top_events=[('PullRequestEvent', 3), ('WatchEvent', 1)]
        )
    }


def test_text_format(sample_activities):
    output = format_as_text('testuser', sample_activities, 18, {'remaining': 59})

    assert 'testuser' in output
    assert 'user/repo1 (OWNED)' in output
    assert 'other/repo2' in output
    assert 'PushEvent: 10 occurrences' in output
    assert 'Total repositories: 2' in output
    assert 'Rate limit remaining: 59/60' in output


def test_text_format_empty():
    output = format_as_text('testuser', {}, 0, None)
    assert 'No recent public events' in output


def test_json_format(sample_activities):
    output = format_as_json('testuser', sample_activities, 18, {'remaining': 59})
    data = json.loads(output)

    assert data['username'] == 'testuser'
    assert data['total_events'] == 18
    assert data['total_repos'] == 2
    assert len(data['repositories']) == 2

    repo1 = data['repositories'][0]
    assert repo1['name'] == 'user/repo1'
    assert repo1['is_owned']
    assert repo1['total_events'] == 15
    assert repo1['top_events'][0]['type'] == 'PushEvent'
