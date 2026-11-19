DEFAULT_COMMAND_TIMEOUT_IN_SECONDS = 120
STARTUP_FAILED_EXIT_CODE = -2
STARTUP_FAILED_MESSAGE = "The executable could not be started."
ALLOWED_EXECUTABLES = frozenset({"git", "claude", "codex"})
FORBIDDEN_EXECUTABLES = frozenset(
    {"sh", "bash", "zsh", "dash", "fish", "env", "sudo", "su", "xargs", "eval", "exec"}
)
SAFE_ENVIRONMENT_NAMES = ("PATH", "HOME", "LANG", "LC_ALL", "TMPDIR")
EMPTY_ARGUMENTS_MESSAGE = "A command needs at least one argument."
EXECUTABLE_NOT_ALLOWED_MESSAGE = "Executable is not on the trial allowlist."
DIRECTORY_OUTSIDE_WORKSPACE_MESSAGE = "Working directory is outside the runner workspace."
