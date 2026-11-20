from antibody.github.collect.schema import Actor
from antibody.sources.identify.logins import BOT_LOGIN_SUFFIX

BOT_TYPE_NAME = "Bot"


def is_actor_a_bot(actor: Actor) -> bool:
    """Tell whether a GitHub actor is a bot account.

    Args:
        actor: The author of a comment or review.

    Returns:
        True for the Bot account type or a login ending in `[bot]`.
    """
    return actor.type_name == BOT_TYPE_NAME or actor.login.endswith(BOT_LOGIN_SUFFIX)
