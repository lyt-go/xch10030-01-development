"""运输记录领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class TransportRecordService(BaseModuleService):
    MODULE = "transport_record"
    ENTITY = "运输档案"
    OPERATION_TERM = "安排运输"
    ACTION_HOLD = None
    LIST_FIELDS = ["运输任务", "文物清单", "运输方式", "承运单位", "起运时间", "到达时间", "押运人", "备注说明"]
    REQUIRED_FIELDS = ["运输任务", "文物清单", "运输方式"]
    STATUS_ORDER = ["待运输", "运输中", "已到达", "异常滞留"]
    ACTION_RULES = {"安排运输": "运输中", "起运登记": "已到达", "到达验收": "异常滞留", "异常报告": "待运输"}
    NEGATIVE_ACTIONS = []
