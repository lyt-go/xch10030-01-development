"""数字化项目领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class DigitizeProjectService(BaseModuleService):
    MODULE = "digitize_project"
    ENTITY = "采集任务"
    OPERATION_TERM = "开始采集"
    ACTION_HOLD = None
    LIST_FIELDS = ["关联藏品", "采集方式", "分辨率", "数据格式", "存储路径", "操作人", "完成日期", "备注说明"]
    REQUIRED_FIELDS = ["关联藏品", "采集方式", "分辨率"]
    STATUS_ORDER = ["待采集", "采集完成", "已处理", "已入库", "需补拍"]
    ACTION_RULES = {"开始采集": "采集完成", "完成采集": "已处理", "数据处理": "已入库", "数据入库": "需补拍"}
    NEGATIVE_ACTIONS = []
