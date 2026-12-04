"""Durable module records; a write transaction holds its snapshot through validation."""

from contextlib import closing, contextmanager
from contextvars import ContextVar
import json
import os
from pathlib import Path
import sqlite3

from app.seed import SEED_ROWS


class Store:
    def __init__(self):
        self.path = Path(os.environ.get("WORKBENCH_DB", "runtime/workbench.sqlite3"))
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.active = ContextVar("workbench_transaction", default=None)
        with closing(self.connect()) as db, db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS modules (name TEXT PRIMARY KEY, records TEXT NOT NULL)"
            )
            db.executemany(
                "INSERT OR IGNORE INTO modules VALUES (?,?)",
                [
                    (name, json.dumps(rows, ensure_ascii=False))
                    for name, rows in SEED_ROWS.items()
                ],
            )
            self._migrate(db)

    def _migrate(self, db: sqlite3.Connection) -> None:
        """旧版本数据库升级：补齐验收分部位结论，引入分部位返工单模块。"""
        row = db.execute("SELECT records FROM modules WHERE name=?", ("restore_accept",)).fetchone()
        if row:
            records = json.loads(row[0])
            changed = False
            seed_accept = {item["id"]: item for item in SEED_ROWS["restore_accept"]}
            for entry in records:
                if "分部位结论" not in entry:
                    entry["分部位结论"] = seed_accept.get(entry["id"], {}).get("分部位结论", [])
                    changed = True
            if changed:
                db.execute(
                    "UPDATE modules SET records=? WHERE name=?",
                    (json.dumps(records, ensure_ascii=False), "restore_accept"),
                )
        db.execute(
            "INSERT OR IGNORE INTO modules VALUES (?,?)",
            ("rework_order", json.dumps(SEED_ROWS["rework_order"], ensure_ascii=False)),
        )

    def connect(self):
        return sqlite3.connect(self.path, timeout=10)

    @contextmanager
    def edit(self, *modules: str):
        """开启写事务；modules 中的模块共享同一快照，提交时一并持久化。"""
        targets = modules or (None,)  # 空元组时退化为只读式上下文（不应出现）
        with closing(self.connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            snapshots = {module: self.read(db, module) for module in targets}
            primary = targets[0]
            token = self.active.set((db, primary, snapshots[primary], snapshots))
            try:
                yield
                for module in targets:
                    db.execute(
                        "UPDATE modules SET records=? WHERE name=?",
                        (json.dumps(snapshots[module], ensure_ascii=False), module),
                    )
            finally:
                self.active.reset(token)

    @staticmethod
    def read(db, module):
        row = db.execute(
            "SELECT records FROM modules WHERE name=?", (module,)
        ).fetchone()
        return json.loads(row[0]) if row else []

    def module_names(self):
        return sorted(SEED_ROWS)

    def rows(self, module):
        active = self.active.get()
        if active:
            db, current, records, snapshots = active
            if module == current:
                return records
            # 事务内对其他模块的读写也走同一批内存快照，保证跨模块写回可见
            if module in snapshots:
                return snapshots[module]
            return self.read(db, module)
        with closing(self.connect()) as db:
            return self.read(db, module)

    def find(self, module, entry_id):
        return next((row for row in self.rows(module) if row["id"] == entry_id), None)

    def overview(self):
        with closing(self.connect()) as db:
            modules = []
            for key, encoded in db.execute(
                "SELECT name, records FROM modules ORDER BY name"
            ):
                rows = json.loads(encoded)
                modules.append(
                    dict(
                        name=key,
                        created=len(rows),
                        pending=sum(bool(r.get("pending")) for r in rows),
                        abnormal=sum(bool(r.get("abnormal")) for r in rows),
                    )
                )
        cards = [{"label": "业务模块", "value": len(modules)}]
        for field, label in [
            ("created", "记录总数"),
            ("pending", "待处理"),
            ("abnormal", "异常量"),
        ]:
            cards.append({"label": label, "value": sum(row[field] for row in modules)})
        return {"cards": cards, "modules": modules}


store = Store()
