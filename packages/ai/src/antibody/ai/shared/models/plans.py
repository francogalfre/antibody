from pathlib import Path

from pydantic import TypeAdapter

from antibody.contracts.configuration.schema import ModelPlan

MODEL_PLANS_ADAPTER: TypeAdapter[dict[str, ModelPlan]] = TypeAdapter(dict[str, ModelPlan])
PLANS_FILE_PATH = Path(__file__).parent / "plans.json"
DEFAULT_MODEL_PLANS: dict[str, ModelPlan] = MODEL_PLANS_ADAPTER.validate_json(
    PLANS_FILE_PATH.read_text(encoding="utf-8")
)
