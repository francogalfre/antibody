import pytest

from antibody.action.writer.neutralize import neutralize_text, render_code_span

REPOSITORY = "acme/widgets"
OWN_URL = "https://github.com/acme/widgets/pull/1"


def test_a_url_inside_this_repository_is_kept() -> None:
    assert OWN_URL in neutralize_text(f"see {OWN_URL}", REPOSITORY)


def test_a_url_inside_this_repository_is_kept_with_any_case() -> None:
    url = "HTTPS://GitHub.com/Acme/Widgets/issues/2"

    assert url in neutralize_text(f"see {url}", REPOSITORY)


@pytest.mark.parametrize(
    "url",
    [
        "https://evil.example/x",
        "http://evil.example/x",
        "HTTPS://EVIL.EXAMPLE/x",
        "//evil.example/x",
        "www.evil.example/x",
        "WWW.EVIL.EXAMPLE",
        "javascript:alert(1)",
        "JavaScript:alert(1)",
        "data:text/html;base64,AAAA",
        "ftp://evil.example/x",
        "file:///etc/passwd",
        "https://github.com/other/repository/pull/1",
        "https://github.com/acme/widgets-evil/pull/1",
        "https://github.com@evil.example/acme/widgets/",
        "https://evil.example/https://github.com/acme/widgets/",
    ],
)
def test_every_foreign_url_is_removed(url: str) -> None:
    cleaned = neutralize_text(f"before {url} after", REPOSITORY)

    assert "evil" not in cleaned
    assert "alert" not in cleaned
    assert "passwd" not in cleaned
    assert "other/repository" not in cleaned
    assert "[link removed]" in cleaned


def test_a_markdown_link_to_a_foreign_target_loses_its_target() -> None:
    cleaned = neutralize_text("[click](https://evil.example/x) now", REPOSITORY)

    assert "evil" not in cleaned


def test_a_javascript_link_glued_to_an_allowed_url_is_still_removed() -> None:
    cleaned = neutralize_text(f"[a]({OWN_URL})[b](javascript:alert(1))", REPOSITORY)

    assert "javascript" not in cleaned
    assert OWN_URL in cleaned


def test_images_are_removed() -> None:
    cleaned = neutralize_text(f"![p]({OWN_URL}.png) text", REPOSITORY)

    assert "![" not in cleaned
    assert "[link removed]" in cleaned


def test_angle_brackets_and_ampersands_are_escaped() -> None:
    cleaned = neutralize_text("<script>alert(1)</script> &#64;octocat <!-- x -->", REPOSITORY)

    assert "<" not in cleaned
    assert ">" not in cleaned
    assert "&lt;script&gt;" in cleaned
    assert "&amp;#64;" in cleaned


def test_an_autolink_in_angle_brackets_is_neutralized() -> None:
    cleaned = neutralize_text("<https://evil.example/x>", REPOSITORY)

    assert "evil" not in cleaned
    assert "<" not in cleaned


def test_mentions_are_broken() -> None:
    cleaned = neutralize_text("cc @octocat and @acme/team", REPOSITORY)

    assert "@octocat" not in cleaned
    assert "@acme" not in cleaned
    assert "octocat" in cleaned


INVISIBLE_CODES = (0x202E, 0x202A, 0x2066, 0x200B, 0x200D, 0xFEFF)


@pytest.mark.parametrize("code", INVISIBLE_CODES)
def test_bidirectional_and_zero_width_characters_are_stripped(code: int) -> None:
    cleaned = neutralize_text(f"safe{chr(code)}text", REPOSITORY)

    assert cleaned == "safetext"


def test_newlines_survive_and_control_characters_do_not() -> None:
    assert neutralize_text("a\nb\x00c\x1b", REPOSITORY) == "a\nbc"


def test_a_backtick_in_a_path_cannot_close_the_code_span() -> None:
    span = render_code_span("a`b")

    assert span == "``a`b``"


def test_a_path_made_of_backticks_gets_a_longer_fence_and_padding() -> None:
    assert render_code_span("`x`") == "`` `x` ``"


def test_a_code_span_stays_on_one_line_without_invisible_characters() -> None:
    assert render_code_span(f"a\nb{chr(0x202E)}c") == "`a bc`"


def test_a_plain_path_is_a_plain_code_span() -> None:
    assert render_code_span("AGENTS.md") == "`AGENTS.md`"
