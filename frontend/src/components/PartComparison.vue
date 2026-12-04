<template>
  <section class="part-compare" data-testid="part-comparison">
    <div class="section-head">
      <h3>分部位对照视图</h3>
      <div class="filter-line">
        <label>
          <span>验收记录</span>
          <select v-model.number="selectedAccept" data-testid="compare-accept-filter">
            <option :value="0">全部验收记录</option>
            <option v-for="row in acceptRows" :key="row.id" :value="Number(row.id)">
              #{{ row.id }} {{ row['关联方案'] }}（{{ row.status }}）
            </option>
          </select>
        </label>
        <button class="btn" type="button" data-testid="compare-refresh" @click="load">刷新对照</button>
      </div>
    </div>

    <p v-if="loading" class="muted">正在加载分部位结论…</p>
    <p v-else-if="!items.length" class="empty-state">暂未登记分部位验收结论</p>

    <div v-else class="compare-grid">
      <article
        v-for="item in items"
        :key="`${item.验收记录id}-${item.部位}`"
        class="part-card"
        :data-testid="`part-card-${item.验收记录id}-${item.部位}`"
        :data-conclusion="item.结论"
      >
        <header class="part-card-head">
          <div>
            <strong class="part-name">{{ item.部位 }}</strong>
            <span class="muted small">{{ item.关联方案 }} · 验收单 #{{ item.验收记录id }}</span>
          </div>
          <span :class="['conclusion-badge', conclusionClass(item.结论)]" data-testid="part-conclusion">
            {{ item.结论 }}
          </span>
        </header>

        <dl class="part-meta">
          <div><dt>裂纹位置</dt><dd>{{ item.裂纹位置 || '—' }}</dd></div>
          <div><dt>检查情况</dt><dd>{{ item.检查情况 || '—' }}</dd></div>
          <div><dt>检查人 / 日期</dt><dd>{{ item.检查人 }} · {{ item.检查日期 }}</dd></div>
        </dl>

        <div class="evidence-block">
          <h4>检查证据（{{ item.证据.length }}）</h4>
          <ul class="evidence-list">
            <li v-for="(ev, idx) in item.证据" :key="idx" :class="{ conflict: ev.位置冲突 }">
              <span class="evidence-name">{{ ev.照片名称 }}</span>
              <span class="muted small">{{ ev.裂纹位置 }}</span>
              <span v-if="ev.位置冲突" class="conflict-tag">位置冲突</span>
            </li>
            <li v-if="!item.证据.length" class="muted small">无证据</li>
          </ul>
        </div>

        <div class="rework-block">
          <h4>返工单（{{ item.返工单.length }}）</h4>
          <ul class="rework-list">
            <li v-for="o in item.返工单" :key="o.返工单号">
              <button class="link" type="button" @click="$emit('open-order', o.返工单id)">
                {{ o.返工单号 }}
              </button>
              <span class="muted small">{{ o.状态 }} · {{ o.领用人 || '待领取' }}</span>
              <span v-if="o.位置冲突" class="conflict-tag">冲突待核</span>
            </li>
            <li v-if="!item.返工单.length" class="muted small">
              {{ item.结论 === '通过' ? '该部位已通过，不进入返工清单' : '暂无返工单' }}
            </li>
          </ul>
        </div>

        <div v-if="item.复验历史.length" class="recheck-block">
          <h4>复验历史（{{ item.复验历史.length }}）</h4>
          <ul class="rework-list">
            <li v-for="(h, idx) in item.复验历史" :key="idx">
              <span :class="['recheck-dot', h.复验结果 === '通过' ? 'pass' : 'fail']"></span>
              <span class="small">{{ h.复验日期 }} {{ h.复验人 }} {{ h.复验结果 }}</span>
              <span v-if="h.复验意见" class="muted small">— {{ h.复验意见 }}</span>
            </li>
          </ul>
        </div>
      </article>
    </div>
  </section>
</template>

<script setup lang="ts">
import { onMounted, ref, watch } from 'vue'

import { fetchPartComparison } from '@/api/backend-service'
import type { EntryRow, PartComparisonItem } from '@/data/types'

const props = defineProps<{ acceptRows: EntryRow[] }>()
const emit = defineEmits<{ (event: 'open-order', id: number): void }>()

const items = ref<PartComparisonItem[]>([])
const loading = ref(false)
const selectedAccept = ref(0)

async function load() {
  loading.value = true
  try {
    items.value = await fetchPartComparison(selectedAccept.value || undefined)
  } finally {
    loading.value = false
  }
}

watch(selectedAccept, load)
onMounted(load)

defineExpose({ reload: load })

function conclusionClass(conclusion: string): string {
  if (conclusion === '通过') return 'badge-pass'
  if (conclusion === '补做') return 'badge-rework'
  return 'badge-recheck'
}
</script>

<style scoped>
.section-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 12px;
}
.section-head h3 { margin: 0; }
.filter-line { display: flex; gap: 10px; align-items: flex-end; }
.filter-line label span { display: block; font-size: 12px; color: var(--muted); }
.filter-line select { padding: 7px 10px; border: 1px solid #9eafa4; border-radius: 6px; font: inherit; }
.compare-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
  gap: 14px;
}
.part-card {
  background: #fff;
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 14px;
  border-top: 4px solid #94a3b8;
}
.part-card[data-conclusion='通过'] { border-top-color: #16a34a; }
.part-card[data-conclusion='补做'] { border-top-color: #dc2626; }
.part-card[data-conclusion='复验中'] { border-top-color: #d97706; }
.part-card-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; }
.part-name { font-size: 17px; }
.small { font-size: 12px; }
.muted { color: var(--muted); }
.conclusion-badge {
  padding: 3px 10px;
  border-radius: 999px;
  font-size: 12px;
  white-space: nowrap;
}
.badge-pass { background: #dcfce7; color: #15803d; }
.badge-rework { background: #fee2e2; color: #b91c1c; }
.badge-recheck { background: #fef3c7; color: #b45309; }
.part-meta { margin: 10px 0; display: grid; gap: 6px; }
.part-meta dt { font-size: 12px; color: var(--muted); }
.part-meta dd { margin: 2px 0 0; font-size: 13px; }
.evidence-block, .rework-block, .recheck-block {
  border-top: 1px dashed var(--border);
  padding-top: 8px;
  margin-top: 8px;
}
.evidence-block h4, .rework-block h4, .recheck-block h4 { margin: 0 0 6px; font-size: 13px; }
.evidence-list, .rework-list { list-style: none; margin: 0; padding: 0; display: grid; gap: 5px; }
.evidence-list li {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  padding: 5px 8px;
  border-radius: 6px;
  background: #f6f8fb;
  flex-wrap: wrap;
}
.evidence-list li.conflict { background: #fef2f2; border: 1px solid #fecaca; }
.evidence-name { font-weight: 600; }
.conflict-tag {
  background: #dc2626;
  color: #fff;
  font-size: 11px;
  padding: 1px 7px;
  border-radius: 999px;
}
.rework-list li { display: flex; align-items: center; gap: 8px; font-size: 13px; flex-wrap: wrap; }
.recheck-dot { width: 9px; height: 9px; border-radius: 50%; display: inline-block; }
.recheck-dot.pass { background: #16a34a; }
.recheck-dot.fail { background: #dc2626; }
.empty-state { text-align: center; color: var(--muted); padding: 24px; }
</style>
