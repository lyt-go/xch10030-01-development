"""学术成果领域服务：字段、状态和动作来自业务配置，数据处理骨架由基类复用。"""
from __future__ import annotations

from app.services.base import BaseModuleService


class ResearchPubService(BaseModuleService):
    MODULE = "research_pub"
    ENTITY = "研究成果"
    OPERATION_TERM = "登记成果"
    ACTION_HOLD = None
    LIST_FIELDS = ["成果标题", "研究领域", "作者", "发表刊物", "发表时间", "关联文物", "登记日期", "备注说明"]
    REQUIRED_FIELDS = ["成果标题", "研究领域", "作者"]
    STATUS_ORDER = ["待登记", "已登记", "已发表", "已收录", "已归档"]
    ACTION_RULES = {"登记成果": "已登记", "确认发表": "已发表", "收录登记": "已收录", "档案归档": "已归档"}
    NEGATIVE_ACTIONS = []
