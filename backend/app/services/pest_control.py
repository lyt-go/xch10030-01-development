"""虫霉防治领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class PestControlService(BaseModuleService):
    MODULE = "pest_control"
    ENTITY = "防治记录"
    OPERATION_TERM = "放置监测"
    ACTION_HOLD = None
    LIST_FIELDS = ["监测区域", "虫害种类", "霉变程度", "处理方法", "处理效果", "操作人", "处理日期", "备注说明"]
    REQUIRED_FIELDS = ["监测区域", "虫害种类", "霉变程度"]
    STATUS_ORDER = ["待检查", "已检查", "发现异常", "已处理", "需复查"]
    ACTION_RULES = {"放置监测": "已检查", "检查结果": "发现异常", "发现异常": "已处理", "处理完成": "需复查"}
    NEGATIVE_ACTIONS = []
