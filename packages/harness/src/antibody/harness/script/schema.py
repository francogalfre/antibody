from antibody.contracts.base.model import ContractModel


class KnownCommands(ContractModel):
    package_script_names: frozenset[str] = frozenset()
    executables: frozenset[str] = frozenset()
    make_targets: frozenset[str] = frozenset()
    just_recipes: frozenset[str] = frozenset()
