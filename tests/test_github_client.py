import pytest
from unittest.mock import Mock

from src.github_client import GitHubClient, GitHubAPIError, RateLimitError, UserNotFoundError


def test_successful_fetch(mocker):
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = [
        {'type': 'PushEvent', 'repo': {'name': 'user/repo'}},
        {'type': 'IssueCommentEvent', 'repo': {'name': 'user/repo2'}}
    ]
    mock_response.headers = {'x-ratelimit-remaining': '59', 'x-ratelimit-reset': '1234567890'}

    mocker.patch('requests.Session.get', return_value=mock_response)

    client = GitHubClient()
    events = client.get_user_events('testuser')

    assert len(events) == 2
    assert events[0]['type'] == 'PushEvent'
    assert client.rate_limit_remaining == 59


def test_user_not_found(mocker):
    mock_response = Mock()
    mock_response.status_code = 404
    mock_response.headers = {}

    mocker.patch('requests.Session.get', return_value=mock_response)

    client = GitHubClient()
    with pytest.raises(UserNotFoundError):
        client.get_user_events('nonexistent')


def test_rate_limit_exceeded(mocker):
    mock_response = Mock()
    mock_response.status_code = 403
    mock_response.headers = {'x-ratelimit-remaining': '0', 'x-ratelimit-reset': '1234567890'}

    mocker.patch('requests.Session.get', return_value=mock_response)

    client = GitHubClient()
    with pytest.raises(RateLimitError):
        client.get_user_events('testuser')


def test_retry_on_server_error(mocker):
    mock_responses = [
        Mock(status_code=500, headers={}),
        Mock(status_code=500, headers={}),
        Mock(
            status_code=200,
            headers={'x-ratelimit-remaining': '58', 'x-ratelimit-reset': '1234567890'},
            json=lambda: [{'type': 'PushEvent', 'repo': {'name': 'user/repo'}}]
        )
    ]

    mocker.patch('requests.Session.get', side_effect=mock_responses)
    mocker.patch('time.sleep')

    client = GitHubClient()
    events = client.get_user_events('testuser')

    assert len(events) == 1


def test_max_retries(mocker):
    mock_response = Mock()
    mock_response.status_code = 500
    mock_response.headers = {}

    mocker.patch('requests.Session.get', return_value=mock_response)
    mocker.patch('time.sleep')

    client = GitHubClient()
    with pytest.raises(GitHubAPIError):
        client.get_user_events('testuser')
