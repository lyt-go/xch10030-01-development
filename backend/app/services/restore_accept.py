"""修复验收领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class RestoreAcceptService(BaseModuleService):
    MODULE = "restore_accept"
    ENTITY = "验收记录"
    OPERATION_TERM = "组织验收"
    ACTION_HOLD = None
    LIST_FIELDS = ["关联方案", "验收项目", "验收标准", "验收结果", "整改意见", "验收人", "验收日期", "备注说明"]
    REQUIRED_FIELDS = ["关联方案", "验收项目", "验收标准"]
    STATUS_ORDER = ["待验收", "验收中", "通过", "需整改", "不通过"]
    ACTION_RULES = {"组织验收": "验收中", "通过验收": "通过", "提出整改": "需整改", "验收不通过": "不通过"}
    NEGATIVE_ACTIONS = []
