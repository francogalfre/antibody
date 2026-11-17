from antibody.sources.fingerprint.compute import compute_finding_id, compute_group_fingerprint


def test_finding_id_is_stable_and_depends_on_the_node() -> None:
    first = compute_finding_id("acme/widgets", "PRRC_1")

    assert first == compute_finding_id("acme/widgets", "PRRC_1")
    assert first != compute_finding_id("acme/widgets", "PRRC_2")


def test_group_fingerprint_ignores_the_order_of_findings() -> None:
    assert compute_group_fingerprint(("b", "a", "c")) == compute_group_fingerprint(("c", "a", "b"))


def test_group_fingerprint_changes_when_a_finding_is_added() -> None:
    assert compute_group_fingerprint(("a", "b")) != compute_group_fingerprint(("a", "b", "c"))
