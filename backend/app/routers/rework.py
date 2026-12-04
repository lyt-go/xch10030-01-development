"""分部位返工工作台专用路由。

通用列表/详情/导出仍走 /api/rework_order 资源路由；本文件只承载返工领域动作：
签发、领取、补记证据、交回补做记录、复验，以及分部位对照和可开工位置查询。
"""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter

from app.schemas import (
    ActionResult,
    ClaimPayload,
    EvidencePayload,
    EntryPayload,
    RecheckPayload,
    RepairRecordPayload,
)
from app.services import service_for
from app.services.rework_order import ReworkOrderService

router = APIRouter(prefix="/api/rework", tags=["分部位返工工作台"])


def _service() -> ReworkOrderService:
    service = service_for("rework_order")
    assert isinstance(service, ReworkOrderService)
    return service


@router.get("/workbench")
def workbench() -> dict[str, Any]:
    """返工工作台：状态分列统计与全部返工单。"""
    return _service().workbench_overview()


@router.get("/part-comparison")
def part_comparison(accept_id: int | None = None) -> dict[str, Any]:
    """验收页面分部位对照视图。"""
    return {"items": _service().part_comparison(accept_id)}


@router.get("/startable")
def startable_positions() -> dict[str, Any]:
    """修复实施工作台读取可开工的具体位置。"""
    return {"items": _service().startable_positions()}


@router.post("/orders", response_model=ActionResult)
def issue_order(payload: EntryPayload) -> ActionResult:
    """依据验收结论对单个部位签发返工单。"""
    entry, message = _service().issue_order(payload.values)
    return ActionResult(ok=entry is not None, message=message, entry=entry)


@router.post("/orders/{order_id}/claim", response_model=ActionResult)
def claim_order(order_id: int, payload: ClaimPayload) -> ActionResult:
    entry, message = _service().claim_order(order_id, payload.worker)
    return ActionResult(ok=entry is not None, message=message, entry=entry)


@router.post("/orders/{order_id}/evidence", response_model=ActionResult)
def append_evidence(order_id: int, payload: EvidencePayload) -> ActionResult:
    entry, message = _service().append_evidence(order_id, payload.model_dump(), payload.操作人)
    return ActionResult(ok=entry is not None, message=message, entry=entry)


@router.post("/orders/{order_id}/repair", response_model=ActionResult)
def submit_repair(order_id: int, payload: RepairRecordPayload) -> ActionResult:
    entry, message = _service().submit_repair(order_id, payload.model_dump(), payload.操作人)
    return ActionResult(ok=entry is not None, message=message, entry=entry)


@router.post("/orders/{order_id}/recheck", response_model=ActionResult)
def recheck(order_id: int, payload: RecheckPayload) -> ActionResult:
    entry, message = _service().recheck(
        order_id, {"复验通过": payload.复验通过, "复验意见": payload.复验意见}, payload.复验人)
    return ActionResult(ok=entry is not None, message=message, entry=entry)
