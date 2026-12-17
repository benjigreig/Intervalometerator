"""Shared pytest setup: loads the web app with the hardware faked, and ties tests to user stories.

The app is not a package. Its source file is ``Raspberry Pi/www/intvlm8r.py.new`` (upstream's upgrade
mechanism copies it to ``intvlm8r.py``), and it opens the I2C bus, the camera logging and Redis at import
time. So this file, in order:

1. points ``HOME`` at a temporary folder (the app computes its photo and log paths from it at import),
2. puts fake ``smbus2`` and ``gphoto2`` modules in ``sys.modules``,
3. swaps Redis for an in-memory cache,
4. loads the ``.py.new`` file under the name ``intvlm8r``.

No application code is changed. See ``project/user-stories.md`` for the story IDs.
"""

import importlib.machinery
import importlib.util
import os
import re
import sys
from pathlib import Path

import pytest

import fakes

REPO_ROOT = Path(__file__).resolve().parent.parent
WWW_DIR = REPO_ROOT / "Raspberry Pi" / "www"
APP_SOURCE = WWW_DIR / "intvlm8r.py.new"
USER_STORIES = REPO_ROOT / "project" / "user-stories.md"


def known_story_ids():
    """Return the story IDs (``US-01`` and so on) that exist in project/user-stories.md."""
    return set(re.findall(r"^### (US-\d+)\b", USER_STORIES.read_text(encoding="utf-8"), flags=re.MULTILINE))


def pytest_configure(config):
    """Register the ``story`` marker."""
    config.addinivalue_line("markers", "story(id, title): ties a test to a user story, as 'US-NN: title'")


def pytest_collection_modifyitems(items):
    """Require a real story on every test, and show each test as 'US-NN: title'.

    Raises:
        pytest.UsageError: If a test has no ``story`` marker, or names a story that isn't in
            project/user-stories.md.
    """
    known = known_story_ids()
    for item in items:
        marker = item.get_closest_marker("story")
        if marker is None or len(marker.args) != 2:
            raise pytest.UsageError(f"{item.nodeid}: add @pytest.mark.story('US-NN', 'scenario title')")
        story_id, title = marker.args
        if story_id not in known:
            raise pytest.UsageError(f"{item.nodeid}: {story_id} is not in project/user-stories.md")
        item._nodeid = f"{item.nodeid.split('::')[0]}::{story_id}: {title}"


@pytest.fixture(scope="session")
def app_module(tmp_path_factory):
    """Load the web app once per test session, with hardware, Redis and the clock's home folder faked.

    Returns:
        The imported ``intvlm8r`` module.
    """
    home = tmp_path_factory.mktemp("home")
    (home / "www" / "static").mkdir(parents=True)
    os.environ["HOME"] = str(home)

    sys.modules["smbus2"] = fakes.make_smbus2_module()
    sys.modules["gphoto2"] = fakes.make_gphoto2_module()
    sys.path.insert(0, str(WWW_DIR))  # for "from imageformat_map import ..."

    import flask_caching

    real_cache = flask_caching.Cache

    class MemoryCache(real_cache):
        """flask_caching.Cache that ignores the app's Redis settings and keeps values in memory."""

        def __init__(self, app=None, config=None, **kwargs):
            super().__init__(app, config={"CACHE_TYPE": "SimpleCache"}, **kwargs)

    flask_caching.Cache = MemoryCache
    try:
        loader = importlib.machinery.SourceFileLoader("intvlm8r", str(APP_SOURCE))
        spec = importlib.util.spec_from_loader("intvlm8r", loader)
        module = importlib.util.module_from_spec(spec)
        sys.modules["intvlm8r"] = module
        loader.exec_module(module)
    finally:
        flask_caching.Cache = real_cache

    module.app.config.update(TESTING=True)
    # The app keeps its settings next to its code; send them to the temporary folder instead.
    module.iniFile = str(home / "intvlm8r.ini")
    return module


@pytest.fixture(autouse=True)
def no_sleeping(monkeypatch):
    """Make ``time.sleep`` instant, because the app pauses between I2C retries and camera tries."""
    monkeypatch.setattr("time.sleep", lambda seconds: None)


@pytest.fixture
def arduino():
    """The fake Arduino, reset to healthy defaults for each test."""
    fakes.ARDUINO.reset()
    return fakes.ARDUINO


@pytest.fixture
def client(app_module, arduino, monkeypatch):
    """A Flask test client for the app, with the Arduino reset and no Celery workers to ask.

    The app inspects the Celery workers in a ``before_request`` hook (``getCeleryTasks``), so every request
    would otherwise wait for Redis.
    """
    monkeypatch.setattr(app_module.celery.control, "inspect", lambda *args, **kwargs: fakes.FakeCeleryInspect())
    return app_module.app.test_client()


@pytest.fixture
def logged_in_client(app_module, client):
    """A test client that has signed in with the app's built-in user."""
    name, details = next(iter(app_module.users.items()))
    response = client.post("/login", data={"username": name, "password": details["password"]})
    assert response.status_code == 302
    return client
