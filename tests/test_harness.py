"""Checks that the harness itself works: the app loads and talks to the fake Arduino."""

from pathlib import Path

import pytest

from conftest import WWW_DIR


@pytest.mark.story("US-17", "The app loads with the Pi, camera and Arduino faked")
def test_app_loads_with_fakes(app_module, arduino):
    """The app imports without hardware and its I2C bus is the fake Arduino."""
    assert app_module.address == 0x04
    assert app_module.bus is arduino
    # Settings must go to the temporary home, never into the repository next to the app's code:
    assert WWW_DIR not in Path(app_module.iniFile).parents


@pytest.mark.story("US-17", "A bad Arduino reply can be simulated")
def test_fake_arduino_can_return_a_faulty_rtc_reply(app_module, arduino):
    """The fake can return the faulty-RTC date string from upstream #122."""
    arduino.replies["0"] = "20000000"
    assert app_module.readFromArduino("0", "String", False) == "20000000"
