"""病害评估领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class DamageAssessService(BaseModuleService):
    MODULE = "damage_assess"
    ENTITY = "评估记录"
    OPERATION_TERM = "开始评估"
    ACTION_HOLD = None
    LIST_FIELDS = ["关联藏品", "病害类型", "病害程度", "病害部位", "成因分析", "评估人", "评估日期", "备注说明"]
    REQUIRED_FIELDS = ["关联藏品", "病害类型", "病害程度"]
    STATUS_ORDER = ["待评估", "评估中", "已评估", "需复查"]
    ACTION_RULES = {"开始评估": "评估中", "完成评估": "已评估", "申请复查": "需复查", "复查完成": "待评估"}
    NEGATIVE_ACTIONS = []
