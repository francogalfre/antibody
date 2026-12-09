import re

AST_GREP_CONFIGURATION_NAMES = frozenset({"sgconfig.yml", "sgconfig.yaml"})
SEMGREP_CONFIGURATION_NAMES = frozenset({".semgrep.yml", ".semgrep.yaml", "semgrep.yml"})
ESLINT_CONFIGURATION_PATTERN = re.compile(r"(?:eslint\.config\.[cm]?[jt]s|\.eslintrc(?:\.\w+)?)")
RELATIVE_REFERENCE_PATTERN = re.compile(
    r"""(?:from\s+|require\(\s*|import\(\s*|rulePaths\s*:\s*\[\s*)["'](\.{1,2}/[^"'\s*?{}]+)["']"""
)
RULE_FILE_SUFFIXES = frozenset({".yml", ".yaml"})
REFERENCE_SUFFIX_PROBES = ("", ".js", ".mjs", ".cjs", ".ts", ".json", "/index.js", "/index.ts")
