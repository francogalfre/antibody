EMPTY_CHANGE_REASON = (
    "Every file of the patch is empty or only whitespace, so it changes nothing. "
    "Write the real content or return no change."
)
DEAD_RULE_DIRECTORY_REASON = (
    "{path} lists the rule directory {directory}, which holds no rule file in the repository "
    "or in the patch. Add the rules to the patch or remove the configuration."
)
ZERO_RULES_REASON = (
    "{path} configures a rule engine with zero rules. "
    "Write at least one real rule in the same patch or remove the configuration."
)
MISSING_IMPORT_REASON = (
    "{path} refers to {reference}, which exists neither in the repository nor in the patch. "
    "Add that file to the patch or remove the reference."
)
