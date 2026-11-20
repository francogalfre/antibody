from antibody.contracts.base.model import ContractModel
from antibody.contracts.tool.enums import ToolCategory, ToolName


class DetectedTool(ContractModel):
    name: ToolName
    category: ToolCategory
    evidence_path: str
