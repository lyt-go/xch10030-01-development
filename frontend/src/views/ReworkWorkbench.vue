<template>
  <section class="page" data-module="rework_order">
    <header class="page-head">
      <div>
        <h2>分部位返工工作台</h2>
        <p class="page-desc">
          依据验收结论按部位签发返工单；一处位置一张单子，同部位前单未办结只保留一个有效实施指派，
          领取后固化指派凭证，复验只重开该位置。
        </p>
      </div>
      <div class="page-actions">
        <button class="btn primary" type="button" data-testid="open-issue" @click="showIssue = true">
          签发分部位返工单
        </button>
        <button class="btn" type="button" data-testid="rework-refresh" @click="loadAll">刷新工作台</button>
      </div>
    </header>

    <p v-if="errorMessage" class="error-text">{{ errorMessage }}</p>

    <div class="stat-row">
      <article v-for="card in cards" :key="card.label" class="stat-card"
               :class="{ alert: card.label.includes('冲突') && card.value > 0 }">
        <span class="stat-label">{{ card.label }}</span>
        <strong class="stat-value">{{ card.value }}</strong>
      </article>
    </div>

    <div class="kanban">
      <section v-for="column in columns" :key="column.status" class="kanban-col"
               :data-testid="`kanban-${column.status}`">
        <header class="kanban-head">
          <h3>{{ column.label }}</h3>
          <span class="count-pill">{{ column.items.length }}</span>
        </header>
        <article
          v-for="order in column.items"
          :key="order.id"
          class="order-card"
          :data-testid="`order-card-${order.id}`"
          :data-status="order.status"
        >
          <div class="order-card-head">
            <strong>{{ order.返工单号 }}</strong>
            <span v-if="hasConflict(order)" class="conflict-tag">位置冲突待核</span>
          </div>
          <p class="order-title">{{ order.文物名称 }} · {{ order.部位 }}</p>
          <dl class="order-meta">
            <div><dt>缺陷位置</dt><dd>{{ order.缺陷位置 }}</dd></div>
            <div><dt>领用人</dt><dd>{{ order.领用人 || '待领取' }}</dd></div>
            <div><dt>签发</dt><dd>{{ order.签发人 }} · {{ order.签发日期 }}</dd></div>
          </dl>
          <button class="btn small-btn" type="button" :data-testid="`open-order-${order.id}`"
                  @click="openOrder(order.id)">
            查看凭证 / 办理
          </button>
        </article>
        <p v-if="!column.items.length" class="empty-state small">暂无单子</p>
      </section>
    </div>

    <IssueReworkModal
      v-if="showIssue"
      :accept-rows="acceptRows"
      :comparison="comparison"
      @close="showIssue = false"
      @issued="onIssued"
    />
    <ReworkOrderDetail
      :order="activeOrder"
      @close="activeOrder = null"
      @changed="onChanged"
    />
  </section>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'

import {
  fetchAcceptList,
  fetchPartComparison,
  fetchReworkOrder,
  fetchReworkWorkbench,
} from '@/api/backend-service'
import IssueReworkModal from '@/components/IssueReworkModal.vue'
import ReworkOrderDetail from '@/components/ReworkOrderDetail.vue'
import type {
  EntryRow,
  PartComparisonItem,
  ReworkOrder,
  WorkbenchColumn,
} from '@/data/types'

const cards = ref<{ label: string; value: number }[]>([])
const columns = ref<WorkbenchColumn[]>([])
const acceptRows = ref<EntryRow[]>([])
const comparison = ref<PartComparisonItem[]>([])
const showIssue = ref(false)
const activeOrder = ref<ReworkOrder | null>(null)
const errorMessage = ref('')

function hasConflict(order: ReworkOrder): boolean {
  return order.status !== '复验通过' && order.证据.some((ev) => ev.位置冲突)
}

async function loadAll() {
  errorMessage.value = ''
  try {
    const [workbench, accepts, parts] = await Promise.all([
      fetchReworkWorkbench(),
      fetchAcceptList(),
      fetchPartComparison(),
    ])
    cards.value = workbench.cards
    columns.value = workbench.columns
    acceptRows.value = accepts
    comparison.value = parts
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '返工工作台加载失败'
  }
}

async function openOrder(id: number) {
  activeOrder.value = await fetchReworkOrder(id)
}

async function onIssued() {
  showIssue.value = false
  await loadAll()
}

async function onChanged() {
  if (activeOrder.value) {
    activeOrder.value = await fetchReworkOrder(activeOrder.value.id)
  }
  await loadAll()
}

onMounted(loadAll)
</script>

<style scoped>
.kanban {
  display: grid;
  grid-template-columns: repeat(4, minmax(240px, 1fr));
  gap: 14px;
  align-items: start;
}
.kanban-col {
  background: #eef2ef;
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 10px;
  min-height: 200px;
}
.kanban-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }
.kanban-head h3 { margin: 0; font-size: 15px; }
.count-pill { background: #fff; border: 1px solid var(--border); border-radius: 999px; padding: 1px 9px; font-size: 12px; }
.order-card {
  background: #fff;
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 11px 12px;
  margin-bottom: 10px;
  display: grid;
  gap: 6px;
}
.order-card-head { display: flex; justify-content: space-between; align-items: center; gap: 6px; }
.order-title { margin: 0; font-weight: 600; font-size: 14px; }
.order-meta { margin: 0; display: grid; gap: 4px; }
.order-meta dt { font-size: 11px; color: var(--muted); }
.order-meta dd { margin: 0; font-size: 13px; }
.small-btn { min-height: 32px; padding: 4px 10px; font-size: 13px; }
.conflict-tag { background: #dc2626; color: #fff; font-size: 11px; padding: 1px 8px; border-radius: 999px; }
.stat-card.alert { border-top-color: #dc2626; }
.small { font-size: 12px; }
.empty-state { text-align: center; color: var(--muted); }
@media (max-width: 1100px) {
  .kanban { grid-template-columns: repeat(2, 1fr); }
}
@media (max-width: 720px) {
  .kanban { grid-template-columns: 1fr; }
}
</style>
