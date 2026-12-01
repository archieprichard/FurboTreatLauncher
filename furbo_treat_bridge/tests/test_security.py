"""Security behaviour: token handling, log contents and the bind address."""

from __future__ import annotations

import logging
from pathlib import Path

import bridge as bridge_mod
from bridge import StateStore
from tokens import MIN_TOKEN_LENGTH, api_token

APP = Path(__file__).resolve().parents[1] / "app"


def test_generated_token_is_printed_only_when_first_made(tmp_path, caplog):
    store = StateStore(tmp_path / "state.json")
    with caplog.at_level(logging.INFO):
        first = api_token("", store)
    assert first in caplog.text
    assert len(first) >= 40

    caplog.clear()
    with caplog.at_level(logging.INFO):
        again = api_token("", StateStore(tmp_path / "state.json"))
    assert again == first
    assert first not in caplog.text  # later starts don't leak it
    assert first[:4] in caplog.text and "show_api_token" in caplog.text


def test_show_api_token_prints_it_again(tmp_path, caplog):
    store = StateStore(tmp_path / "state.json")
    token = api_token("", store)
    caplog.clear()
    with caplog.at_level(logging.INFO):
        api_token("", store, show=True)
    assert token in caplog.text


def test_configured_token_is_never_logged(tmp_path, caplog):
    secret = "correct-horse-battery-staple-42"
    with caplog.at_level(logging.DEBUG):
        assert api_token(f"  {secret} ", StateStore(tmp_path / "s.json")) == secret
    assert secret not in caplog.text


def test_short_configured_token_warns(tmp_path, caplog):
    with caplog.at_level(logging.WARNING):
        api_token("1234", StateStore(tmp_path / "s.json"))
    assert f"at least {MIN_TOKEN_LENGTH}" in caplog.text
    assert "1234" not in caplog.text.replace("(4 characters)", "")


def test_email_is_masked_in_logs():
    assert bridge_mod._mask_email("opman@example.com") == "o***@example.com"
    assert bridge_mod._mask_email("not-an-email") == "***"


def test_api_listens_on_this_machine_only_by_default():
    main = (APP / "main.py").read_text()
    assert '"0.0.0.0" if raw.get("listen_on_network") else "127.0.0.1"' in main
    config = (APP.parent / "config.yaml").read_text()
    assert "listen_on_network: false" in config
    assert "\nports:" not in config  # nothing published to the network


def test_auth_uses_a_constant_time_compare():
    assert "hmac.compare_digest" in (APP / "server.py").read_text()


def test_ffmpeg_runs_without_a_shell():
    source = (APP / "photos.py").read_text()
    assert "shell=True" not in source and "subprocess.run(" in source
