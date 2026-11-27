
import pytest
from backend.first_agent import route_request


@pytest.mark.parametrize(
    "category, expected_route",
    [
        ("IT", "IT"),
        ("HR", "HR"),
        ("FINANCE", "FINANCE"),
        ("SECURITY", "SECURITY"),
        ("GENERAL", "GENERAL"),
    ],
)
def test_route_request(category, expected_route):

    state = {
        "request_category": category
    }

    result = route_request(state)

    assert result == expected_route
