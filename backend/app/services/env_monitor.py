"""环境监控领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class EnvMonitorService(BaseModuleService):
    MODULE = "env_monitor"
    ENTITY = "环境记录"
    OPERATION_TERM = "记录数据"
    ACTION_HOLD = None
    LIST_FIELDS = ["监测区域", "温度", "湿度", "光照", "有害气体", "监测人", "监测日期", "备注说明"]
    REQUIRED_FIELDS = ["监测区域", "温度", "湿度"]
    STATUS_ORDER = ["已记录", "正常范围", "超出标准", "已调控"]
    ACTION_RULES = {"记录数据": "正常范围", "标记正常": "超出标准", "超出警报": "已调控", "调控处理": "已记录"}
    NEGATIVE_ACTIONS = []
