import json
import re

from pydantic import JsonValue, TypeAdapter, ValidationError

from antibody.harness.settings.commands import collect_hook_commands, is_hook_command_unsafe
from antibody.harness.settings.enums import SettingsRefusal
from antibody.harness.settings.patterns import SETTINGS_ALLOWED_KEYS
from antibody.harness.settings.schema import SettingsVerdict

HOOKS_KEY = "hooks"

SETTINGS_ADAPTER = TypeAdapter(dict[str, JsonValue])


def find_settings_keys(path: str) -> frozenset[str] | None:
    """Give the keys an agent settings file may change, or None for any other path.

    Args:
        path: Path relative to the repository root.

    Returns:
        The changeable top-level keys when the path is a guarded settings file.
    """
    for pattern, keys in SETTINGS_ALLOWED_KEYS.items():
        if re.fullmatch(pattern, path):
            return keys

    return None


def _parse_object(text: str) -> dict[str, JsonValue] | None:
    try:
        return SETTINGS_ADAPTER.validate_json(text)

    except ValidationError:
        return None


def _canonical(value: JsonValue) -> str:
    return json.dumps(value, sort_keys=True)


def _find_changed_keys(
    current: dict[str, JsonValue], proposed: dict[str, JsonValue]
) -> frozenset[str]:
    return frozenset(
        key
        for key in current.keys() | proposed.keys()
        if (key in current) != (key in proposed)
        or _canonical(current.get(key)) != _canonical(proposed.get(key))
    )


def _find_new_hook_commands(
    current: dict[str, JsonValue], proposed: dict[str, JsonValue]
) -> frozenset[str]:
    current_commands = collect_hook_commands(current.get(HOOKS_KEY))

    return collect_hook_commands(proposed.get(HOOKS_KEY)) - current_commands


def _find_text_refusal(
    allowed_keys: frozenset[str], current_text: str | None, proposed_text: str
) -> SettingsRefusal | None:
    proposed = _parse_object(proposed_text)

    if proposed is None:
        return SettingsRefusal.INVALID_JSON

    current = _parse_object(current_text) if current_text is not None else {}

    if current is None:
        return SettingsRefusal.CURRENT_INVALID

    if not _find_changed_keys(current, proposed) <= allowed_keys:
        return SettingsRefusal.FORBIDDEN_KEY

    new_commands = _find_new_hook_commands(current, proposed)

    if any(is_hook_command_unsafe(command) for command in new_commands):
        return SettingsRefusal.UNSAFE_HOOK

    return None


def check_settings_change(
    path: str, current_text: str | None, proposed_text: str | None
) -> SettingsVerdict:
    """Allow a change to an agent settings file only when it touches nothing but hooks.

    Any other top-level key (permissions, env, apiKeyHelper, MCP servers, model) is
    refused, and so is a new hook command that fetches from the network, runs a shell
    string or points outside the repository. Other paths are allowed here.

    Args:
        path: Path relative to the repository root.
        current_text: The file content in the checkout, or None when it does not exist.
        proposed_text: The content the patch writes, or None for a deletion.

    Returns:
        A verdict that carries a fixed refusal sentence when the change is not allowed.
    """
    allowed_keys = find_settings_keys(path)

    if allowed_keys is None:
        return SettingsVerdict()

    if proposed_text is None:
        return SettingsVerdict(reason=SettingsRefusal.DELETED)

    return SettingsVerdict(reason=_find_text_refusal(allowed_keys, current_text, proposed_text))
