import { request } from './client'
import { moduleMeta } from '@/data/modules'
import type {
  ActionResult,
  EntryRow,
  OverviewResult,
  PageResult,
  PartComparisonItem,
  ReworkOrder,
  StartablePosition,
  WorkbenchColumn,
} from '@/data/types'

export { moduleMeta }

export async function listEntries(
  key: string,
  filters: Record<string, string> = {},
): Promise<PageResult> {
  const query = new URLSearchParams(filters)
  query.set('size', '200')
  const items: EntryRow[] = []
  for (let page = 1; ; page++) {
    query.set('page', String(page))
    const response = await request(`/api/${key}?${query}`)
    if (!response.ok) throw new Error('业务数据读取失败')
    const result: PageResult = await response.json()
    items.push(...result.items)
    if (!result.items.length || items.length >= result.total) {
      return { ...result, items, total: items.length }
    }
  }
}

export async function createEntry(
  key: string,
  values: Record<string, string>,
): Promise<ActionResult> {
  const response = await request(`/api/${key}`, {
    method: 'POST',
    body: JSON.stringify({ values }),
  })
  return await response.json()
}

export async function runAction(
  key: string,
  id: number,
  action: string,
): Promise<ActionResult> {
  const response = await request(`/api/${key}/${id}/actions`, {
    method: 'POST',
    body: JSON.stringify({ action }),
  })
  return await response.json()
}

export async function downloadEntries(
  key: string,
  filters: Record<string, string> = {},
): Promise<void> {
  const query = new URLSearchParams(filters).toString()
  const response = await request(`/api/${key}/export?${query}`)
  if (!response.ok) throw new Error('业务数据导出失败')
  const url = URL.createObjectURL(await response.blob())
  const anchor = document.createElement('a')
  anchor.href = url
  anchor.download = `${key}.csv`
  document.body.appendChild(anchor)
  anchor.click()
  document.body.removeChild(anchor)
  URL.revokeObjectURL(url)
}

export async function loadOverview(): Promise<OverviewResult> {
  const response = await request('/api/overview')
  if (!response.ok) throw new Error('运营概览读取失败')
  return await response.json()
}

// ── 分部位返工工作台专用接口 ─────────────────────────────────────────

export async function fetchReworkWorkbench(): Promise<{
  cards: { label: string; value: number }[]
  columns: WorkbenchColumn[]
}> {
  const response = await request('/api/rework/workbench')
  if (!response.ok) throw new Error('返工工作台数据读取失败')
  return await response.json()
}

export async function fetchPartComparison(acceptId?: number): Promise<PartComparisonItem[]> {
  const query = acceptId ? `?accept_id=${acceptId}` : ''
  const response = await request(`/api/rework/part-comparison${query}`)
  if (!response.ok) throw new Error('分部位对照数据读取失败')
  const payload = await response.json()
  return payload.items as PartComparisonItem[]
}

export async function fetchStartable(): Promise<StartablePosition[]> {
  const response = await request('/api/rework/startable')
  if (!response.ok) throw new Error('可开工位置读取失败')
  const payload = await response.json()
  return payload.items as StartablePosition[]
}

export async function issueReworkOrder(values: Record<string, string | number>): Promise<ActionResult> {
  const response = await request('/api/rework/orders', {
    method: 'POST',
    body: JSON.stringify({ values }),
  })
  return await response.json()
}

export async function claimReworkOrder(id: number, worker: string): Promise<ActionResult> {
  const response = await request(`/api/rework/orders/${id}/claim`, {
    method: 'POST',
    body: JSON.stringify({ worker }),
  })
  return await response.json()
}

export async function appendReworkEvidence(
  id: number,
  evidence: Record<string, string>,
): Promise<ActionResult> {
  const response = await request(`/api/rework/orders/${id}/evidence`, {
    method: 'POST',
    body: JSON.stringify(evidence),
  })
  return await response.json()
}

export async function submitReworkRepair(
  id: number,
  record: Record<string, string>,
): Promise<ActionResult> {
  const response = await request(`/api/rework/orders/${id}/repair`, {
    method: 'POST',
    body: JSON.stringify(record),
  })
  return await response.json()
}

export async function recheckReworkOrder(
  id: number,
  payload: { 复验通过: boolean; 复验意见: string; 复验人: string },
): Promise<ActionResult> {
  const response = await request(`/api/rework/orders/${id}/recheck`, {
    method: 'POST',
    body: JSON.stringify(payload),
  })
  return await response.json()
}

export async function fetchReworkOrder(id: number): Promise<ReworkOrder> {
  const response = await request(`/api/rework_order/${id}`)
  if (!response.ok) throw new Error('返工单详情读取失败')
  return (await response.json()) as ReworkOrder
}

export async function fetchAcceptList(): Promise<EntryRow[]> {
  const result = await listEntries('restore_accept')
  return result.items
}
