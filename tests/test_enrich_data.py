import re
import pytest
from src.enrich_data import TokenManager, fetch_with_recursion
from unittest.mock import MagicMock

BATCH = [f"dev{i}" for i in range(10)]

def fetch_logins(request_fails):
    """Fetch BATCH from a fake GitHub that returns a 502 when request_fails(logins) is true."""
    def post(url, json, **kwargs):
        users = re.findall(r'(\w+): user\(login: "([^"]+)"\)', json["query"])
        if request_fails([login for _, login in users]):
            return MagicMock(status_code=502, text="502 Bad Gateway", headers={})
        response = MagicMock(status_code=200, headers={})
        response.json.return_value = {"data": {alias: {"login": login} for alias, login in users}}
        return response

    session = MagicMock()
    session.post.side_effect = post
    data = fetch_with_recursion(BATCH, TokenManager(["fake-token"]), session)
    return [raw_user["login"] for raw_user in data.values()]

@pytest.mark.parametrize("max_users", [10, 5, 3, 1])
def test_split_batch_keeps_every_user(max_users):
    assert fetch_logins(lambda logins: len(logins) > max_users) == BATCH

def test_split_batch_only_drops_the_user_that_fails():
    expected = [login for login in BATCH if login != "dev3"]
    assert fetch_logins(lambda logins: "dev3" in logins) == expected

def test_split_batch_is_empty_when_every_request_fails():
    assert fetch_logins(lambda logins: True) == []
