"""标准管理领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class StandardRegService(BaseModuleService):
    MODULE = "standard_reg"
    ENTITY = "标准文献"
    OPERATION_TERM = "登记标准"
    ACTION_HOLD = None
    LIST_FIELDS = ["标准编号", "标准名称", "发布机构", "适用范围", "实施日期", "替代版本", "管理员", "备注说明"]
    REQUIRED_FIELDS = ["标准编号", "标准名称", "发布机构"]
    STATUS_ORDER = ["现行", "即将实施", "已废止", "更新中"]
    ACTION_RULES = {"登记标准": "现行", "确认现行": "即将实施", "标记废止": "已废止", "更新版本": "更新中"}
    NEGATIVE_ACTIONS = []
