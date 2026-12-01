"""The API token the integration uses to reach the bridge."""

from __future__ import annotations

import logging
import secrets

from bridge import StateStore

_LOGGER = logging.getLogger("furbo_treat_bridge")

MIN_TOKEN_LENGTH = 16


def api_token(configured: str, store: StateStore, *, show: bool = False) -> str:
    """The configured token, or one generated once and kept.

    A generated token is printed in full only when it's first made (or when
    show_api_token is on), not on every start: add-on logs often get copied
    into forum posts and bug reports.
    """
    if configured.strip():
        token = configured.strip()
        if len(token) < MIN_TOKEN_LENGTH:
            _LOGGER.warning(
                "The api_token in the configuration is short (%d characters). Use at least "
                "%d random characters, or leave it blank to have one generated.",
                len(token),
                MIN_TOKEN_LENGTH,
            )
        return token
    token = store.get("generated_api_token")
    if not token:
        token = secrets.token_urlsafe(32)
        store.update(generated_api_token=token)
        show = True
    if show:
        _LOGGER.warning(
            "No api_token set in the add-on configuration; using a generated one. "
            "Enter this in the Home Assistant integration: %s",
            token,
        )
    else:
        _LOGGER.info(
            "Using the generated API token (starts %s…). To see it again, turn on "
            "show_api_token in the configuration and restart.",
            token[:4],
        )
    return token
