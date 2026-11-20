from antibody.harness.audit.patterns import ROOT_PYPROJECT
from antibody.harness.audit.schema import AuditInput
from antibody.harness.inventory.read import read_regular_text_file
from antibody.harness.manifest.python import parse_pyproject
from antibody.harness.manifest.schema import PyprojectManifest


def load_root_pyproject(audit_input: AuditInput) -> PyprojectManifest | None:
    """Read and parse the pyproject.toml at the root of the checkout.

    Args:
        audit_input: The audit input, which carries the checkout directory.

    Returns:
        The manifest, or None when the checkout has no readable root pyproject.toml.
    """
    path = audit_input.checkout_directory / ROOT_PYPROJECT

    if not path.is_file():
        return None

    text = read_regular_text_file(audit_input.checkout_directory, ROOT_PYPROJECT)

    return None if text is None else parse_pyproject(text)
