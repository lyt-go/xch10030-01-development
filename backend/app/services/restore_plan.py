"""修复方案领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class RestorePlanService(BaseModuleService):
    MODULE = "restore_plan"
    ENTITY = "方案文档"
    OPERATION_TERM = "编制方案"
    ACTION_HOLD = None
    LIST_FIELDS = ["关联藏品", "修复目标", "修复工艺", "所用材料", "操作步骤", "编制人", "编制日期", "备注说明"]
    REQUIRED_FIELDS = ["关联藏品", "修复目标", "修复工艺"]
    STATUS_ORDER = ["编制中", "已审批", "执行中", "已调整", "已完结"]
    ACTION_RULES = {"编制方案": "已审批", "提交审批": "执行中", "执行修复": "已调整", "方案调整": "已完结"}
    NEGATIVE_ACTIONS = []
