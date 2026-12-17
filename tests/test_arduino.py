"""How the web app reads from and writes to the Arduino over I2C, with the Arduino faked."""

import re

import pytest

LOCALHOST = {"REMOTE_ADDR": "127.0.0.1"}


@pytest.mark.story("US-10", "The Arduino's date and time are shown")
def test_date_and_time_come_from_the_arduino(app_module, arduino):
    """A healthy Arduino's date and time are formatted for the page."""
    assert app_module.getArduinoDate() == "2026 Dec 17"
    assert app_module.getArduinoTime() == "23:59:00"


@pytest.mark.story("US-10", "A faulty RTC date shows Unknown instead of failing")
def test_faulty_rtc_date_shows_unknown(app_module, arduino):
    """The faulty-RTC reply '20000000' (upstream #122) is not a date, so the app says Unknown."""
    arduino.replies["0"] = "20000000"
    assert app_module.getArduinoDate() == "Unknown"


@pytest.mark.story("US-13", "A dead I2C bus gives Unknown, not a crash")
def test_i2c_failure_gives_unknown(app_module, arduino):
    """Both read attempts fail, and the app returns 'Unknown' rather than raising."""
    arduino.replies["0"] = OSError("simulated I2C failure")
    assert app_module.readFromArduino("0", "String", False) == "Unknown"
    assert app_module.getArduinoDate() == "Unknown"


@pytest.mark.story("US-10", "Replies stop at the first null byte")
def test_reply_is_trimmed_at_the_first_null(app_module, arduino):
    """The Arduino pads its 32-byte reply with nulls; only the text before them is returned."""
    arduino.replies["6"] = "5.0.1"
    assert app_module.readFromArduino("6", "String", False) == "5.0.1"


@pytest.mark.story("US-10", "Commands reach the Arduino as plain text")
def test_commands_are_sent_as_ascii(app_module, arduino):
    """writeString sends the command text byte for byte."""
    app_module.writeString("WC", 0)
    assert arduino.sent == ["WC"]


@pytest.mark.story("US-13", "A failed I2C write is retried, then given up quietly")
def test_failed_write_does_not_raise(app_module, arduino):
    """Two write attempts fail and the app carries on without an exception."""
    arduino.fail_writes = True
    app_module.writeString("WC", 0)
    assert arduino.sent == []


@pytest.mark.story("US-10", "setTime.py can read the Arduino's clock through /getTime")
def test_get_time_page_for_set_time_script(client, arduino):
    """/getTime returns the markup that setTime.py searches for, with the Arduino's date and time."""
    response = client.get("/getTime", environ_overrides=LOCALHOST)
    assert response.status_code == 200
    assert re.search(r'id="dateTime">2026 Dec 17 23:59:00</div>', response.get_data(as_text=True))


@pytest.mark.story("US-10", "A faulty RTC makes /getTime say Unknown so setTime.py leaves the clock alone")
def test_get_time_page_with_faulty_rtc(client, arduino):
    """setTime.py skips setting the Pi's clock when the page contains 'Unknown'."""
    arduino.replies["0"] = "20000000"
    response = client.get("/getTime", environ_overrides=LOCALHOST)
    assert "Unknown" in response.get_data(as_text=True)


@pytest.mark.story("US-10", "The Pi's time can be sent to the Arduino")
def test_set_arduino_date_time_sends_a_timestamp(client, arduino):
    """/setArduinoDateTime writes 'ST=' followed by a 14-digit timestamp."""
    response = client.get("/setArduinoDateTime", environ_overrides=LOCALHOST)
    assert response.status_code == 200
    assert len(arduino.sent) == 1
    assert re.fullmatch(r"ST=\d{14}", arduino.sent[0])
