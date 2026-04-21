import logging
import time
from typing import Dict, List
import requests

logger = logging.getLogger(__name__)


class GitHubAPIError(Exception):
    pass


class RateLimitError(GitHubAPIError):
    pass


class UserNotFoundError(GitHubAPIError):
    pass


class GitHubClient:
    BASE_URL = "https://api.github.com"

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'GitHub-Activity-Analyzer/1.0',
            'Accept': 'application/vnd.github.v3+json'
        })
        self.rate_limit_remaining = None
        self.rate_limit_reset = None

    def get_user_events(self, username: str, per_page: int = 100) -> List[Dict]:
        url = f"{self.BASE_URL}/users/{username}/events"
        params = {'per_page': min(per_page, 100)}

        for attempt in range(3):
            try:
                response = self.session.get(url, params=params, timeout=10)
                self._update_rate_limit_info(response)

                if response.status_code == 200:
                    events = response.json()
                    logger.info(f"Fetched {len(events)} events for '{username}'")
                    if self.rate_limit_remaining and self.rate_limit_remaining < 10:
                        logger.warning(f"Rate limit low: {self.rate_limit_remaining} remaining")
                    return events

                if response.status_code == 404:
                    raise UserNotFoundError(f"User '{username}' not found")

                if response.status_code == 403 and self.rate_limit_remaining == 0:
                    reset_time = time.strftime('%Y-%m-%d %H:%M:%S',
                                              time.localtime(self.rate_limit_reset))
                    raise RateLimitError(f"Rate limit exceeded. Resets at {reset_time}")

                if response.status_code >= 500 and attempt < 2:
                    time.sleep(2 ** attempt)
                    continue

                raise GitHubAPIError(f"API error: {response.status_code}")

            except requests.exceptions.Timeout:
                if attempt < 2:
                    time.sleep(2 ** attempt)
                    continue
                raise GitHubAPIError("Request timeout")
            except requests.exceptions.RequestException as e:
                raise GitHubAPIError(f"Network error: {e}")

        raise GitHubAPIError("Failed after retries")

    def _update_rate_limit_info(self, response: requests.Response) -> None:
        try:
            self.rate_limit_remaining = int(response.headers.get('x-ratelimit-remaining', 0))
            self.rate_limit_reset = int(response.headers.get('x-ratelimit-reset', 0))
        except (ValueError, TypeError):
            pass

    def get_rate_limit_info(self) -> Dict[str, int]:
        return {
            'remaining': self.rate_limit_remaining,
            'reset': self.rate_limit_reset
        }
