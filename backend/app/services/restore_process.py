"""修复实施领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class RestoreProcessService(BaseModuleService):
    MODULE = "restore_process"
    ENTITY = "实施记录"
    OPERATION_TERM = "开始实施"
    ACTION_HOLD = None
    LIST_FIELDS = ["关联方案", "操作步骤", "使用材料", "操作效果", "前后影像", "操作人", "操作日期", "备注说明"]
    REQUIRED_FIELDS = ["关联方案", "操作步骤", "使用材料"]
    STATUS_ORDER = ["待实施", "实施中", "已完成", "需返工"]
    ACTION_RULES = {"开始实施": "实施中", "完成步骤": "已完成", "记录效果": "需返工", "返工重做": "待实施"}
    NEGATIVE_ACTIONS = []
