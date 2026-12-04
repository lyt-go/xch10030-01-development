/** 工作台的记录、分页结果与操作回执。 */

export type EntryRow = {
  id: number
  status: string
  pending: boolean
  abnormal: boolean
  [field: string]: string | number | boolean
}

export type ModuleMeta = {
  key: string
  name: string
  entity: string
  desc: string
  fields: string[]
  statuses: string[]
  actions: string[]
  actionTargets: Record<string, string>
  hold?: { action: string; source: string; match_field: string; source_status: string; message: string } | null
  metrics: string[]
}

export type PageResult = {
  items: EntryRow[]
  total: number
  page: number
  size: number
}

export type ActionResult = {
  ok: boolean
  message: string
}

export type OverviewResult = {
  cards: { label: string; value: number }[]
  modules: { name: string; created: number; pending: number; abnormal: number }[]
}

export type EvidenceRecord = {
  证据类型: string
  照片名称: string
  裂纹位置: string
  情况说明?: string
  来源?: string
  拍摄时间?: string
  补记时间?: string
  补记人?: string
  位置冲突: boolean
}

export type ClaimSnapshot = {
  返工单号: string
  验收记录id: number
  文物名称: string
  检查部位: string
  裂纹位置: string
  领用人: string
  领取时间: string
  证据: EvidenceRecord[]
}

export type RepairRecord = {
  补做方法: string
  使用材料: string
  补做效果: string
  补做影像?: string
  操作人: string
  交回时间: string
}

export type OrderLog = {
  时间: string
  动作: string
  操作人: string
  说明: string
}

export type ReworkOrder = EntryRow & {
  返工单号: string
  验收记录id: number
  文物名称: string
  藏品编号: string
  部位: string
  缺陷位置: string
  缺陷描述: string
  作业内容: string
  签发人: string
  签发日期: string
  领用人: string
  领取日期: string
  领取快照: ClaimSnapshot | null
  证据: EvidenceRecord[]
  补做记录: RepairRecord | null
  复验结果: string
  复验人: string
  复验日期: string
  操作日志: OrderLog[]
}

export type PartComparisonItem = {
  验收记录id: number
  关联方案: string
  验收人: string
  验收单状态: string
  部位: string
  结论: string
  裂纹位置: string
  检查情况: string
  检查人: string
  检查日期: string
  证据: EvidenceRecord[]
  返工单: { 返工单id: number; 返工单号: string; 状态: string; 领用人: string; 位置冲突: boolean }[]
  复验历史: { 复验日期: string; 复验人: string; 复验结果: string; 复验意见?: string; 返工单号: string }[]
}

export type StartablePosition = {
  返工单id: number
  返工单号: string
  文物名称: string
  部位: string
  缺陷位置: string
  作业内容: string
  领用人: string
  领取日期: string
  在手指派: boolean
}

export type WorkbenchColumn = {
  status: string
  label: string
  items: ReworkOrder[]
}
