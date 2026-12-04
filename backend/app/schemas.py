"""通用接口契约；模块字段由领域服务持有，不再为每个模块复制一份模型类。"""
from __future__ import annotations

from typing import Any, Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class PageResult(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int = 1
    size: int = 20


class ActionResult(BaseModel):
    ok: bool
    message: str
    entry: dict[str, Any] | None = None


class EntryPayload(BaseModel):
    values: dict[str, Any] = Field(default_factory=dict)
    remark: str | None = None


class ActionPayload(BaseModel):
    action: str
    remark: str | None = None


class ClaimPayload(BaseModel):
    worker: str


class EvidencePayload(BaseModel):
    照片名称: str
    裂纹位置: str
    情况说明: str | None = None
    来源: str | None = None
    拍摄时间: str | None = None
    操作人: str = ""


class RepairRecordPayload(BaseModel):
    补做方法: str
    使用材料: str
    补做效果: str
    补做影像: str | None = None
    操作人: str = ""


class RecheckPayload(BaseModel):
    复验通过: bool
    复验意见: str | None = None
    复验人: str
