import re

PATH_REFERENCE_PATTERN = re.compile(r"(?<![\w./:-])(?:[\w.-]+/)+[\w.-]+\.\w+")
CURRENT_DIRECTORY_PREFIX = "./"
