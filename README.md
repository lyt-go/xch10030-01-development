# 文物修复保护档案系统

文物修复师、检测分析师和保护规划师共同管理可移动文物的检测评估、修复方案和预防性保护记录，核验修复效果后按年度汇总保护成果报告。

界面使用 Vue 3 + Vite + TypeScript，服务使用 FastAPI（Python）。
两边各自独立启动，前端 dev server 已关掉自动打开页面，启动后按终端打印的地址手工打开。

## 目录结构

```text
.
├── frontend/                 Vue 3 + Vite + TypeScript 前端
│   ├── src/views/WorkbenchView.vue|tsx  全部模块共享工作台
│   ├── src/data/modules.ts              18个业务模块配置
│   ├── src/api/              统一请求封装
│   └── vite.config.ts        dev server 配置（open: false）
├── backend/                  FastAPI（Python） 后端
│   ├── app/routers/resource.py  通用查询/导出/登记/动作接口
│   ├── app/services/<key>.py    每个模块独立领域逻辑
│   ├── app/services/base.py     共享服务骨架
│   └── app/store.py          内存数据仓库与示例数据
├── .gitignore
└── docker-compose.yml
```

## 启动

### 后端

```bash
cd backend
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
./run.sh
```

健康检查：`curl http://127.0.0.1:8000/api/health`

### 前端

```bash
cd frontend
npm ci
npm run dev
```

前端默认监听 `http://127.0.0.1:5173/`，dev server 不会自动打开浏览器，
需要自己访问。`/api` 由 vite 代理到后端 `http://127.0.0.1:8000`。

## 业务模块

| 模块 | 目录 | 业务对象 | 主要字段 |
| --- | --- | --- | --- |
| 文物登记 | `artifact_register` | 藏品档案 | 藏品编号、藏品名称、年代 |
| 病害评估 | `damage_assess` | 评估记录 | 关联藏品、病害类型、病害程度 |
| 材料分析 | `material_analysis` | 分析报告 | 分析样品、分析方法、成分结果 |
| 修复方案 | `restore_plan` | 方案文档 | 关联藏品、修复目标、修复工艺 |
| 修复实施 | `restore_process` | 实施记录 | 关联方案、操作步骤、使用材料 |
| 修复验收 | `restore_accept` | 验收记录 | 关联方案、验收项目、验收标准、分部位结论 |
| 分部位返工 | `rework_order` | 分部位返工单 | 文物、部位、缺陷位置、作业内容、领取快照、证据、补做记录、复验 |
| 环境监控 | `env_monitor` | 环境记录 | 监测区域、温度、湿度 |
| 虫霉防治 | `pest_control` | 防治记录 | 监测区域、虫害种类、霉变程度 |
| 展览筹划 | `exhibit_plan` | 展览项目 | 展览名称、展览主题、借展文物 |
| 外借管理 | `loan_out` | 借展档案 | 藏品编号、借用单位、借展项目 |
| 运输记录 | `transport_record` | 运输档案 | 运输任务、文物清单、运输方式 |
| 保险管理 | `insurance_policy` | 保单档案 | 关联文物、保险公司、保险金额 |
| 数字化项目 | `digitize_project` | 采集任务 | 关联藏品、采集方式、分辨率 |
| 技艺培训 | `skill_training` | 培训记录 | 培训主题、培训对象、培训讲师 |
| 学术成果 | `research_pub` | 研究成果 | 成果标题、研究领域、作者 |
| 年度报告 | `annual_report` | 保护年报 | 报告年份、保护项目、完成数量 |
| 设备校准 | `equipment_calib` | 计量档案 | 设备名称、设备型号、校准参数 |
| 标准管理 | `standard_reg` | 标准文献 | 标准编号、标准名称、发布机构 |

## 约定

- 全部模块共享`frontend/src/views/WorkbenchView.vue|tsx`和一套资源路由。
- 各模块的校验和状态流转位于对应的服务文件中。
- 列表接口统一返回 `{ items, total, page, size }`，动作接口统一返回 `{ ok, message }`。
- 状态流转只允许在 `app/services` 里改，路由层不做业务判断。

## 分部位返工工作台

修复验收按部位给出结论（验收记录的 `分部位结论`），「分部位返工」工作台据此给每处需补做的位置签发
一张分部位返工单（`rework_order`），把验收、施工、复验约束到具体部位：

- **分部位对照视图**：修复验收页按部位并排展示结论、裂纹位置、检查证据、返工单与复验历史；
  已通过且无返工历史的部位不能签发返工单，不会跟随其他部位重新进入返工清单。
- **唯一有效指派**：同一验收记录的同一部位，前一份返工单未办结（未复验通过）时只允许一张有效
  实施指派，重复签发直接拦截；返工单状态为 `待领取 → 待施工 → 待复验 → 复验通过`。
- **领取凭证固化**：领取瞬间固化检查部位、裂纹位置和当时证据的快照；迟到照片只能补记进证据链，
  与指派位置不一致时标记「位置冲突」，但不覆盖快照、不改变指派部位，已领单子始终可回查领取凭证。
- **修复实施取位置**：修复实施页从已领取返工单读取可开工的具体位置，每个位置仅领用人一人可施工；
  交回补做记录后，修复验收只重开该位置的复验，同一张验收单上其他部位（如已通过的鼎腹）结论不变。

返工专用端点（通用列表/详情/导出仍走 `/api/rework_order` 资源路由）：

| 端点 | 说明 |
| --- | --- |
| `GET /api/rework/workbench` | 返工看板统计与状态分列 |
| `GET /api/rework/part-comparison?accept_id=` | 验收分部位对照视图 |
| `GET /api/rework/startable` | 修复实施可开工位置（唯一在手指派） |
| `POST /api/rework/orders` | 依据验收结论对单部位签发返工单 |
| `POST /api/rework/orders/{id}/claim` | 领取工序并固化凭证快照 |
| `POST /api/rework/orders/{id}/evidence` | 补记迟到证据（自动判定位置冲突） |
| `POST /api/rework/orders/{id}/repair` | 交回补做记录，转待复验 |
| `POST /api/rework/orders/{id}/recheck` | 只重开该部位复验，通过办结/不通过退回施工 |
