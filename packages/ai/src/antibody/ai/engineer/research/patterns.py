import re

TOPIC_PATTERN = re.compile(r"^[A-Za-z0-9 _.\-]+$")
PACKAGE_NAME_PATTERN = re.compile(r"^[A-Za-z0-9@._/:+\-]+$")
VERSION_PATTERN = re.compile(r"^[A-Za-z0-9.+_\-]+$")
STABLE_VERSION_PATTERN = re.compile(r"^v?\d+(\.\d+)*$")
UPPERCASE_PATTERN = re.compile(r"[A-Z]")
