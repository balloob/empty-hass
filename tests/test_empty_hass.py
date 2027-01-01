"""Tests for empty-hass."""

import json
import os
import socket
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

import pytest

from empty_hass import (
    LONG_LIVED_ACCESS_TOKEN,
    PASSWORD,
    USERNAME,
    main,
)


def api_get(port: int, path: str):
    """Send an authenticated GET request."""
    return urlopen(
        Request(
            f"http://localhost:{port}{path}",
            headers={"Authorization": f"Bearer {LONG_LIVED_ACCESS_TOKEN}"},
        ),
        timeout=10,
    )


@contextmanager
def run_empty_hass(temp_dir: Path):
    """Run empty-hass on a free port and yield the process and port when ready."""
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]

    proc = subprocess.Popen(
        [sys.executable, "-m", "empty_hass", "--port", str(port)],
        env={**os.environ, "TMPDIR": str(temp_dir)},
    )
    try:
        deadline = time.monotonic() + 120
        while True:
            assert proc.poll() is None, "empty-hass stopped during startup"
            assert time.monotonic() < deadline, "Home Assistant did not start in time"
            try:
                with api_get(port, "/api/config") as response:
                    if json.load(response)["state"] == "RUNNING":
                        break
            except (URLError, OSError):
                pass
            time.sleep(0.5)
        yield proc, port
    finally:
        proc.terminate()
        proc.wait(timeout=30)


@pytest.fixture(scope="module")
def running_homeassistant(tmp_path_factory):
    """Run empty-hass for the tests in this module."""
    temp_dir = tmp_path_factory.mktemp("empty-hass-test")
    with run_empty_hass(temp_dir) as (_, port):
        (config_dir,) = temp_dir.glob("empty-hass-*")
        yield port, config_dir


def test_index_not_redirected_to_onboarding(running_homeassistant):
    """Test that accessing / does not redirect to /onboarding.html."""
    port, _ = running_homeassistant
    with api_get(port, "/") as response:
        assert response.status == 200
        assert response.url == f"http://localhost:{port}/"


def test_auth_validate_credentials(running_homeassistant):
    """Test that the test user credentials are valid."""
    _, config_dir = running_homeassistant
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "homeassistant",
            "--script",
            "auth",
            "-c",
            str(config_dir),
            "validate",
            USERNAME,
            PASSWORD,
        ],
        capture_output=True,
        text=True,
        timeout=60,
    )

    assert "Auth valid" in result.stdout, (
        f"Auth validation failed: {result.stdout} {result.stderr}"
    )


def test_terminate_stops_homeassistant(tmp_path):
    """Test that SIGTERM stops Home Assistant and removes its configuration."""
    with run_empty_hass(tmp_path) as (proc, port):
        proc.terminate()
        proc.wait(timeout=30)
        with pytest.raises(URLError):
            api_get(port, "/api/config")
        assert not list(tmp_path.glob("empty-hass-*"))


def test_main_prints_access_token(monkeypatch, capsys):
    """Test that the CLI can print the long-lived access token."""
    monkeypatch.setattr(sys, "argv", ["empty-hass", "--print-access-token"])

    assert main() == 0
    assert capsys.readouterr().out == f"{LONG_LIVED_ACCESS_TOKEN}\n"
