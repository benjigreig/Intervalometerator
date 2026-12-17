"""Fakes for the hardware the web app talks to, so tests run without a Pi, camera or Arduino.

Nothing here changes application code. ``conftest.py`` puts these in ``sys.modules`` under the names
the app imports (``smbus2`` and ``gphoto2``) before the app is loaded.
"""

import types

# Good replies for each single-character query the Arduino sketch answers (see project/architecture.md,
# section 2.1). Tests override individual codes to simulate a faulty RTC and similar.
DEFAULT_REPLIES = {
    "0": "20261217",            # RTC date
    "1": "235900",              # RTC time
    "2": "20261217235800:20261218000000",  # last shot : next shot
    "3": "1111111,0,23,15",     # days, hours, interval
    "4": "21,18,24",            # temperatures
    "5": "1415",                # wake Pi at 14:00 for 15 minutes
    "6": "5.0.1",               # Arduino version
    "7": "".join(chr(20) for _ in range(24)),
    "8": "".join(chr(120) for _ in range(24)),
    "9": "45",                  # minute at which the Pi will be shut down
}

I2C_BLOCK_LENGTH = 32  # The Arduino always sends 32 bytes, padded with nulls


class FakeArduino:
    """Stands in for the Arduino on the I2C bus (``smbus2.SMBus``).

    Attributes:
        replies: Maps a query code ("0" to "9") to the reply string, or to an exception instance
            that is raised instead, to simulate an I2C failure.
        sent: Every command string the Pi has written, in order (for example ``"WC"``).
        fail_writes: When true, writes raise ``OSError``.
    """

    def __init__(self):
        self.reset()

    def reset(self):
        """Return to a healthy Arduino with default replies and nothing sent."""
        self.replies = dict(DEFAULT_REPLIES)
        self.sent = []
        self.fail_writes = False

    # --- the part of the smbus2.SMBus interface the app uses ---

    def read_i2c_block_data(self, address, register, length):
        """Answer a query the way the sketch's ``receiveEvent`` and ``sendData`` do.

        Args:
            address: I2C address (ignored).
            register: The ASCII code of the query character, as the app passes it.
            length: Number of bytes requested.

        Returns:
            A list of ``length`` ints: the reply as ASCII, padded with nulls.

        Raises:
            Exception: Whatever instance the test put in ``replies`` for this code.
        """
        code = chr(register)
        reply = self.replies.get(code, f"Bad request - {register}")
        if isinstance(reply, Exception):
            raise reply
        data = [ord(c) for c in reply][:length]
        return data + [0] * (length - len(data))

    def write_i2c_block_data(self, address, register, data):
        """Record a command written by the Pi.

        Raises:
            OSError: If ``fail_writes`` is set.
        """
        if self.fail_writes:
            raise OSError("simulated I2C write failure")
        self.sent.append("".join(chr(b) for b in data))


# One shared Arduino, because the app opens the bus once at import time.
ARDUINO = FakeArduino()


class FakeCeleryInspect:
    """Stands in for ``celery.control.inspect(...)``, which the app calls before every page load.

    Without this, each request waits about six seconds for Redis and the Celery workers to answer.
    Reports one healthy worker with no active tasks.
    """

    def stats(self):
        """Report one worker, so the app doesn't flash 'There are no Celery workers running'."""
        return {"celery_worker@test": {}}

    def active(self):
        """Report that the worker has no active tasks."""
        return {"celery_worker@test": []}


def make_smbus2_module():
    """Build a stand-in ``smbus2`` module whose ``SMBus`` is the shared fake Arduino."""
    module = types.ModuleType("smbus2")
    module.SMBus = lambda bus_number: ARDUINO
    return module


class FakeGPhoto2Error(Exception):
    """Stands in for ``gphoto2.GPhoto2Error``, which carries a readable ``string``."""

    def __init__(self, string="Camera not found"):
        super().__init__(string)
        self.string = string


class FakeCamera:
    """A camera that isn't connected: ``init`` always fails, as when nothing is plugged in."""

    def init(self, context=None):
        """Raise the error python-gphoto2 raises when no camera is found."""
        raise FakeGPhoto2Error("Could not detect any camera")


def make_gphoto2_module():
    """Build a stand-in ``gphoto2`` module with just the names the app uses at import time."""
    module = types.ModuleType("gphoto2")
    module.GPhoto2Error = FakeGPhoto2Error
    module.Camera = FakeCamera
    module.Context = object
    module.check_result = lambda result: result
    module.use_python_logging = lambda mapping=None: object()
    module.gp_context_new = lambda: object()
    for name in ("GP_LOG_ERROR", "GP_LOG_DEBUG", "GP_LOG_VERBOSE", "GP_LOG_DATA"):
        setattr(module, name, 0)
    return module
