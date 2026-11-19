from html import escape


def escape_untrusted_text(text: str) -> str:
    """Neutralize angle brackets so quoted text cannot close its own block.

    Args:
        text: Text written by someone outside the repository.

    Returns:
        The text with markup characters escaped.
    """
    return escape(text, quote=True)


def render_untrusted_block(tag: str, name: str, text: str) -> str:
    """Quote text from the repository or the network in an escaped block.

    Args:
        tag: The element name of the block.
        name: A label that tells what the text is, such as a path.
        text: The untrusted text.

    Returns:
        A block whose content cannot close the block or open another one.
    """
    opening = f'<{tag} name="{escape_untrusted_text(name)}">'

    return f"{opening}\n{escape_untrusted_text(text)}\n</{tag}>"
