"""Web pages, with the camera and Arduino faked."""

import pytest


@pytest.mark.story("US-04", "Pages need a login")
def test_home_page_needs_login(client):
    """A visitor who hasn't signed in is not shown the home page."""
    response = client.get("/")
    assert response.status_code in (302, 401)


@pytest.mark.story("US-04", "A wrong password is refused")
def test_wrong_password_is_refused(client):
    """Bad credentials send the visitor back to the login page."""
    response = client.post("/login", data={"username": "admin", "password": "not-the-password"})
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")


@pytest.mark.story("US-10", "The home page opens with no camera connected")
def test_home_page_without_a_camera(logged_in_client, arduino):
    """With no camera, the home page still loads and says Unknown where it can't tell."""
    response = logged_in_client.get("/")
    assert response.status_code == 200
    assert "Unknown" in response.get_data(as_text=True)
