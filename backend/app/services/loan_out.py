"""外借管理领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class LoanOutService(BaseModuleService):
    MODULE = "loan_out"
    ENTITY = "借展档案"
    OPERATION_TERM = "提交申请"
    ACTION_HOLD = None
    LIST_FIELDS = ["藏品编号", "借用单位", "借展项目", "借出日期", "应还日期", "经办人", "归还状态", "备注说明"]
    REQUIRED_FIELDS = ["藏品编号", "借用单位", "借展项目"]
    STATUS_ORDER = ["申请中", "已批准", "已借出", "已归还", "逾期未还"]
    ACTION_RULES = {"提交申请": "已批准", "批准借出": "已借出", "确认归还": "已归还", "催还通知": "逾期未还"}
    NEGATIVE_ACTIONS = []
