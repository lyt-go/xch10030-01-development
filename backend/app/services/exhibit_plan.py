"""展览筹划领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class ExhibitPlanService(BaseModuleService):
    MODULE = "exhibit_plan"
    ENTITY = "展览项目"
    OPERATION_TERM = "提交审批"
    ACTION_HOLD = None
    LIST_FIELDS = ["展览名称", "展览主题", "借展文物", "展览周期", "展厅区域", "策展人", "开展日期", "备注说明"]
    REQUIRED_FIELDS = ["展览名称", "展览主题", "借展文物"]
    STATUS_ORDER = ["筹划中", "已审批", "布展中", "展览中", "已撤展"]
    ACTION_RULES = {"提交审批": "已审批", "审批通过": "布展中", "开始布展": "展览中", "撤展登记": "已撤展"}
    NEGATIVE_ACTIONS = []
