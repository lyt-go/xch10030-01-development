"""保险管理领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class InsurancePolicyService(BaseModuleService):
    MODULE = "insurance_policy"
    ENTITY = "保单档案"
    OPERATION_TERM = "登记投保"
    ACTION_HOLD = None
    LIST_FIELDS = ["关联文物", "保险公司", "保险金额", "保险期限", "保费金额", "经办人", "投保日期", "备注说明"]
    REQUIRED_FIELDS = ["关联文物", "保险公司", "保险金额"]
    STATUS_ORDER = ["待投保", "已投保", "保障中", "已到期", "理赔中"]
    ACTION_RULES = {"登记投保": "已投保", "续保办理": "保障中", "到期标记": "已到期", "发起理赔": "理赔中"}
    NEGATIVE_ACTIONS = []
