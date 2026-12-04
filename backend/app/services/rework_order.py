"""分部位返工单领域服务。

业务规则（状态流转只允许在此文件内修改）：
1. 返工单按「验收记录 + 部位」签发；已经验收通过的部位不能进入返工清单。
2. 同一部位在前一份返工单未办结（未复验通过）时，只允许存在一张有效实施指派，
   重复签发直接拦截。
3. 领取时固化指派凭证快照（检查部位、裂纹位置、当时证据），迟到照片只能补记、
   不得覆盖快照；照片所指位置与在手指派不一致时标记位置冲突，但不改变指派部位。
4. 修复实施从返工单取得可开工的具体位置；交回补做记录后，修复验收只重开该部位复验，
   同一张验收记录上其他部位（如已通过的鼎腹）结论保持不变。
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

from app.store import store
from app.services.base import BaseModuleService

# 返工单状态：待领取 → 待施工（已领取，唯一在手指派）→ 待复验 → 复验通过（办结）
STATUS_ISSUED = "待领取"
STATUS_CLAIMED = "待施工"
STATUS_RETURNED = "待复验"
STATUS_CLOSED = "复验通过"
OPEN_STATUSES = (STATUS_ISSUED, STATUS_CLAIMED, STATUS_RETURNED)
CLOSED_STATUSES = (STATUS_CLOSED,)

# 验收分部位结论取值
PART_PASS = "通过"
PART_REWORK = "补做"
PART_RECHECK = "复验中"


class ReworkOrderService(BaseModuleService):
    MODULE = "rework_order"
    ENTITY = "分部位返工单"
    OPERATION_TERM = "签发返工单"
    LIST_FIELDS = [
        "返工单号", "文物名称", "部位", "缺陷位置", "缺陷描述", "作业内容",
        "签发人", "签发日期", "领用人", "领取日期", "复验结果", "复验日期",
    ]
    REQUIRED_FIELDS = ["验收记录id", "部位", "缺陷位置", "作业内容", "签发人"]
    STATUS_ORDER = [STATUS_ISSUED, STATUS_CLAIMED, STATUS_RETURNED, STATUS_CLOSED]
    ACTION_RULES: dict[str, str] = {}  # 本模块动作均为专用端点，不走通用动作规则
    NEGATIVE_ACTIONS: list[str] = []

    # ── 工作台辅助查询 ────────────────────────────────────────────────

    def workbench_overview(self) -> dict[str, Any]:
        """返工工作台统计卡片与按状态分列的返工单。"""
        rows = list(store.rows(self.MODULE))
        by_status = {status: [r for r in rows if r.get("status") == status]
                     for status in self.STATUS_ORDER}
        return {
            "cards": [
                {"label": "返工单总数", "value": len(rows)},
                {"label": "待领取", "value": len(by_status[STATUS_ISSUED])},
                {"label": "施工中（唯一在手指派）", "value": len(by_status[STATUS_CLAIMED])},
                {"label": "待复验", "value": len(by_status[STATUS_RETURNED])},
                {"label": "已办结", "value": len(by_status[STATUS_CLOSED])},
                {"label": "位置冲突待核", "value": sum(
                    1 for r in rows if r["status"] != STATUS_CLOSED
                    and any(e.get("位置冲突") for e in r.get("证据", [])))},
            ],
            "columns": [
                {"status": status, "label": status, "items": by_status[status]}
                for status in self.STATUS_ORDER
            ],
        }

    def startable_positions(self) -> list[dict[str, Any]]:
        """修复实施工作台：从已领取返工单取得可开工的具体位置。"""
        result = []
        for row in store.rows(self.MODULE):
            if row.get("status") != STATUS_CLAIMED:
                continue
            result.append({
                "返工单id": row["id"],
                "返工单号": row.get("返工单号"),
                "文物名称": row.get("文物名称"),
                "部位": row.get("部位"),
                "缺陷位置": row.get("缺陷位置"),
                "作业内容": row.get("作业内容"),
                "领用人": row.get("领用人"),
                "领取日期": row.get("领取日期"),
                "在手指派": True,
            })
        return result

    def part_comparison(self, accept_id: int | None = None) -> list[dict[str, Any]]:
        """验收页面的分部位对照视图：部位结论、证据、返工单与复验历史并排对照。"""
        accepts = store.rows("restore_accept")
        if accept_id is not None:
            accepts = [a for a in accepts if a["id"] == accept_id]
        orders = list(store.rows(self.MODULE))
        view: list[dict[str, Any]] = []
        for accept in accepts:
            for part in accept.get("分部位结论", []):
                related = [
                    {
                        "返工单id": o["id"],
                        "返工单号": o.get("返工单号"),
                        "状态": o.get("status"),
                        "领用人": o.get("领用人"),
                        "位置冲突": any(e.get("位置冲突") for e in o.get("证据", [])),
                    }
                    for o in orders
                    if o.get("验收记录id") == accept["id"] and o.get("部位") == part.get("部位")
                ]
                view.append({
                    "验收记录id": accept["id"],
                    "关联方案": accept.get("关联方案"),
                    "验收人": accept.get("验收人"),
                    "验收单状态": accept.get("status"),
                    "部位": part.get("部位"),
                    "结论": part.get("结论"),
                    "裂纹位置": part.get("裂纹位置"),
                    "检查情况": part.get("检查情况"),
                    "检查人": part.get("检查人"),
                    "检查日期": part.get("检查日期"),
                    "证据": part.get("证据", []),
                    "返工单": related,
                    "复验历史": part.get("复验历史", []),
                })
        return view

    # ── 签发：依据验收结论下达分部位返工 ─────────────────────────────

    def issue_order(self, values: dict[str, Any]) -> tuple[dict[str, Any] | None, str]:
        with store.edit(self.MODULE, "restore_accept"):
            accept_id = values.get("验收记录id")
            part = str(values.get("部位") or "").strip()
            defect_pos = str(values.get("缺陷位置") or "").strip()
            work = str(values.get("作业内容") or "").strip()
            issuer = str(values.get("签发人") or "").strip()
            missing = [name for name, value in (
                ("验收记录id", accept_id), ("部位", part), ("缺陷位置", defect_pos),
                ("作业内容", work), ("签发人", issuer),
            ) if value in ("", None)]
            if missing:
                return None, f"缺少必填字段：{'、'.join(missing)}"
            try:
                accept_id = int(accept_id)
            except (TypeError, ValueError):
                return None, "验收记录id必须为数字"

            accept = store.find("restore_accept", accept_id)
            if accept is None:
                return None, f"验收记录 {accept_id} 不存在，无法签发返工单"
            part_entry = next(
                (p for p in accept.get("分部位结论", []) if p.get("部位") == part), None)
            if part_entry is None:
                return None, f"验收记录中没有部位「{part}」的检查结论，不能依据验收下达返工"
            # 规则1：一次验收即通过、从未列入返工的部位不能跟随其他部位进入返工清单；
            # 已办结过返工单的部位若出现新缺陷，允许重新签发（旧单已办结，不违反唯一指派）
            history = [o for o in store.rows(self.MODULE)
                       if o.get("验收记录id") == accept_id and o.get("部位") == part]
            if part_entry.get("结论") == PART_PASS and not history:
                return None, f"部位「{part}」验收结论为通过且无返工历史，不能签发返工单"
            # 规则2：同一部位前单未办结，只允许一张有效实施指派
            blocked = next(
                (o for o in store.rows(self.MODULE)
                 if o.get("验收记录id") == accept_id and o.get("部位") == part
                 and o.get("status") in OPEN_STATUSES),
                None,
            )
            if blocked is not None:
                return None, (
                    f"部位「{part}」已有有效返工单 {blocked.get('返工单号')}"
                    f"（{blocked.get('status')}），前单办结前不能重复签发")

            rows = store.rows(self.MODULE)
            new_id = max((int(r.get("id", 0)) for r in rows), default=0) + 1
            seq = max((int(str(r.get("返工单号", "0")).split("-")[-1]) for r in rows), default=0) + 1
            now = _now()
            entry = {
                "id": new_id,
                "status": STATUS_ISSUED,
                "pending": True,
                "abnormal": False,
                "返工单号": f"RW-2026-{seq:04d}",
                "验收记录id": accept_id,
                "文物名称": _artifact_name(accept),
                "藏品编号": values.get("藏品编号") or _artifact_code(accept),
                "部位": part,
                "缺陷位置": defect_pos,
                "缺陷描述": str(values.get("缺陷描述") or part_entry.get("检查情况") or "").strip(),
                "作业内容": work,
                "签发人": issuer,
                "签发日期": str(values.get("签发日期") or now[:10]),
                "领用人": "",
                "领取日期": "",
                "领取快照": None,
                # 签发时带入验收原证，作为该指派的初始证据链
                "证据": [dict(e) for e in part_entry.get("证据", [])],
                "补做记录": None,
                "复验结果": "",
                "复验人": "",
                "复验日期": "",
                "操作日志": [{
                    "时间": now, "动作": "签发返工单", "操作人": issuer,
                    "说明": f"依据验收记录 {accept_id} 对部位「{part}」签发分部位返工单",
                }],
            }
            rows.append(entry)
            part_entry["结论"] = PART_REWORK
            if not part_entry.get("返工单"):
                part_entry["返工单"] = entry["返工单号"]
            self._save_accept(accept)
            return entry, f"返工单 {entry['返工单号']} 已签发至部位「{part}」"

    # ── 领取：固化指派凭证，保证当前只有一个人能施工 ─────────────────

    def claim_order(self, order_id: int, worker: str) -> tuple[dict[str, Any] | None, str]:
        worker = (worker or "").strip()
        if not worker:
            return None, "领用人不能为空"
        with store.edit(self.MODULE):
            order = store.find(self.MODULE, order_id)
            if order is None:
                return None, f"返工单 {order_id} 不存在"
            if order["status"] != STATUS_ISSUED:
                return None, f"返工单 {order.get('返工单号')} 当前状态为{order['status']}，不能领取"
            now = _now()
            order["status"] = STATUS_CLAIMED
            order["领用人"] = worker
            order["领取日期"] = now[:10]
            # 领取瞬间固化凭证：检查部位、裂纹位置、当时证据，事后补记不得覆盖
            order["领取快照"] = {
                "返工单号": order["返工单号"],
                "验收记录id": order["验收记录id"],
                "文物名称": order["文物名称"],
                "检查部位": order["部位"],
                "裂纹位置": order["缺陷位置"],
                "领用人": worker,
                "领取时间": now,
                "证据": [dict(e) for e in order.get("证据", [])],
            }
            order["操作日志"].append({
                "时间": now, "动作": "领取工序", "操作人": worker,
                "说明": f"领取部位「{order['部位']}」施工指派并固化凭证快照",
            })
            return order, (f"{worker} 已领取 {order['返工单号']}，"
                           f"当前仅其一人可对「{order['部位']}」施工")

    # ── 补记迟到证据：位置冲突只做标记，指派凭证仍可回查 ─────────────

    def append_evidence(
        self, order_id: int, evidence: dict[str, Any], operator: str,
    ) -> tuple[dict[str, Any] | None, str]:
        photo = str(evidence.get("照片名称") or "").strip()
        crack_pos = str(evidence.get("裂纹位置") or "").strip()
        if not photo or not crack_pos:
            return None, "证据必须包含照片名称和裂纹位置"
        with store.edit(self.MODULE):
            order = store.find(self.MODULE, order_id)
            if order is None:
                return None, f"返工单 {order_id} 不存在"
            if order["status"] == STATUS_CLOSED:
                return None, "返工单已办结，不能再补记证据"
            now = _now()
            # 照片所指位置与在手指派不一致 → 标记冲突，但指派部位不变
            conflict = crack_pos != order["缺陷位置"]
            record = {
                "证据类型": "迟到补证",
                "照片名称": photo,
                "裂纹位置": crack_pos,
                "情况说明": str(evidence.get("情况说明") or "").strip(),
                "来源": str(evidence.get("来源") or "事后补传").strip(),
                "拍摄时间": str(evidence.get("拍摄时间") or "").strip(),
                "补记时间": now,
                "补记人": operator,
                "位置冲突": conflict,
            }
            order.setdefault("证据", []).append(record)
            order["操作日志"].append({
                "时间": now, "动作": "补记证据", "操作人": operator,
                "说明": (
                    f"补记照片 {photo}，所指位置「{crack_pos}」"
                    + (f"与在手指派位置「{order['缺陷位置']}」冲突，已标记待核"
                       if conflict else "与指派位置一致")
                ),
            })
            return order, ("证据已补记并标记位置冲突，指派凭证快照保持不变"
                           if conflict else "证据已补记，与指派位置一致")

    # ── 交回补做记录：修复实施完成本位置作业 ─────────────────────────

    def submit_repair(
        self, order_id: int, record: dict[str, Any], operator: str,
    ) -> tuple[dict[str, Any] | None, str]:
        method = str(record.get("补做方法") or "").strip()
        material = str(record.get("使用材料") or "").strip()
        result = str(record.get("补做效果") or "").strip()
        missing = [n for n, v in (("补做方法", method), ("使用材料", material), ("补做效果", result))
                   if not v]
        if missing:
            return None, f"缺少补做记录字段：{'、'.join(missing)}"
        with store.edit(self.MODULE):
            order = store.find(self.MODULE, order_id)
            if order is None:
                return None, f"返工单 {order_id} 不存在"
            if order["status"] != STATUS_CLAIMED:
                return None, f"返工单 {order.get('返工单号')} 状态为{order['status']}，未在施工中，不能交回"
            now = _now()
            order["补做记录"] = {
                "补做方法": method,
                "使用材料": material,
                "补做效果": result,
                "补做影像": str(record.get("补做影像") or "").strip(),
                "操作人": operator or order["领用人"],
                "交回时间": now,
            }
            order["status"] = STATUS_RETURNED
            order["pending"] = True
            order["操作日志"].append({
                "时间": now, "动作": "交回补做记录", "操作人": operator or order["领用人"],
                "说明": f"部位「{order['部位']}」补做完成，等待该位置复验",
            })
            return order, f"补做记录已交回，验收将只重开部位「{order['部位']}」的复验"

    # ── 复验：只重开该位置，其他部位结论保持不变 ─────────────────────

    def recheck(
        self, order_id: int, payload: dict[str, Any], inspector: str,
    ) -> tuple[dict[str, Any] | None, str]:
        passed = bool(payload.get("复验通过"))
        opinion = str(payload.get("复验意见") or "").strip()
        if not inspector.strip():
            return None, "复验人不能为空"
        with store.edit(self.MODULE, "restore_accept"):
            order = store.find(self.MODULE, order_id)
            if order is None:
                return None, f"返工单 {order_id} 不存在"
            if order["status"] != STATUS_RETURNED:
                return None, f"返工单 {order.get('返工单号')} 状态为{order['status']}，尚不能复验"
            now = _now()
            order["复验人"] = inspector.strip()
            order["复验日期"] = now[:10]
            order["复验结果"] = "复验通过" if passed else "复验不通过"
            order["操作日志"].append({
                "时间": now,
                "动作": "复验通过" if passed else "复验不通过",
                "操作人": inspector.strip(),
                "说明": opinion or ("仅对部位「%s」重开复验" % order["部位"]),
            })

            accept = store.find("restore_accept", order["验收记录id"])
            part_entry = None
            if accept is not None:
                part_entry = next(
                    (p for p in accept.get("分部位结论", [])
                     if p.get("部位") == order["部位"]), None)
            if passed:
                order["status"] = STATUS_CLOSED
                order["pending"] = False
                if part_entry is not None:
                    part_entry["结论"] = PART_PASS
                    part_entry.setdefault("复验历史", []).append({
                        "复验日期": now[:10], "复验人": inspector.strip(),
                        "复验结果": "通过", "复验意见": opinion,
                        "返工单号": order["返工单号"],
                    })
                self._save_accept(accept)
                return order, f"部位「{order['部位']}」复验通过，返工单办结"
            # 复验不通过：该部位继续挂在同一返工单上重新施工，其他部位不受影响
            order["status"] = STATUS_CLAIMED
            order["abnormal"] = True
            if part_entry is not None:
                part_entry["结论"] = PART_REWORK
                part_entry.setdefault("复验历史", []).append({
                    "复验日期": now[:10], "复验人": inspector.strip(),
                    "复验结果": "不通过", "复验意见": opinion,
                    "返工单号": order["返工单号"],
                })
            order["操作日志"].append({
                "时间": now, "动作": "退回重新施工", "操作人": inspector.strip(),
                "说明": f"复验不通过，部位「{order['部位']}」退回施工，原领用人继续办理",
            })
            self._save_accept(accept)
            return order, f"部位「{order['部位']}」复验不通过，退回重新施工"

    # ── 内部工具 ──────────────────────────────────────────────────────

    @staticmethod
    def _save_accept(accept: dict[str, Any] | None) -> None:
        if accept is None:
            return
        # 同事务内写回验收模块（store.edit 已持有连接，rows() 读取同一份快照）
        for row in store.rows("restore_accept"):
            if row["id"] == accept["id"]:
                row.update(accept)
                break


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def _artifact_name(accept: dict[str, Any]) -> str:
    plan = str(accept.get("关联方案") or "")
    return plan.replace("修复方案", "") or ""


def _artifact_code(accept: dict[str, Any]) -> str:
    name = _artifact_name(accept)
    artifact = next(
        (a for a in store.rows("artifact_register") if a.get("藏品名称") == name), None)
    return str(artifact.get("藏品编号", "")) if artifact else ""
