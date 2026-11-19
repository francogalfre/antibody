import re

from antibody.action.writer.limits import GITHUB_URL_PREFIX, LINK_REMOVED_TEXT, MENTION_BREAK

URL_PATTERN = re.compile(r"https?://\S+")
IMAGE_PATTERN = re.compile(r"!\[[^\]]*\]\([^)]*\)")


def replace_foreign_url(match: re.Match[str]) -> str:
    """Keep a github.com url and replace every other one."""
    url = match.group(0)

    if url.startswith(GITHUB_URL_PREFIX):
        return url

    return LINK_REMOVED_TEXT


def neutralize_text(text: str) -> str:
    """Make model-written text safe to publish: no images, no foreign urls, no mentions."""
    without_images = IMAGE_PATTERN.sub(LINK_REMOVED_TEXT, text)
    without_foreign_urls = URL_PATTERN.sub(replace_foreign_url, without_images)

    return without_foreign_urls.replace("@", MENTION_BREAK)
