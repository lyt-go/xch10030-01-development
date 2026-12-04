<template>
  <div class="stack-view">
    <WorkbenchView module-key="restore_process" />

    <section class="startable-wrap" data-testid="startable-panel">
      <header class="section-head">
        <h3>返工可开工位置</h3>
        <button class="btn" type="button" @click="loadStartable">刷新可开工位置</button>
      </header>
      <p class="page-desc">
        可开工的具体位置来自已领取的分部位返工单；每个位置只对应一张在手指派，当前仅领用人可施工。
      </p>
      <div class="table-scroll">
        <table class="data-table">
          <thead>
            <tr>
              <th>返工单号</th><th>文物</th><th>部位</th><th>缺陷位置</th>
              <th>作业内容</th><th>唯一可施工人</th><th>领取日期</th><th>办理</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="pos in positions" :key="pos.返工单id" :data-testid="`startable-${pos.返工单id}`">
              <td>{{ pos.返工单号 }}</td>
              <td>{{ pos.文物名称 }}</td>
              <td><strong>{{ pos.部位 }}</strong></td>
              <td>{{ pos.缺陷位置 }}</td>
              <td>{{ pos.作业内容 }}</td>
              <td><span class="worker-badge">{{ pos.领用人 }}</span></td>
              <td>{{ pos.领取日期 }}</td>
              <td>
                <button class="link" type="button" @click="openOrder(pos.返工单id)">
                  查看凭证 / 交回补做
                </button>
              </td>
            </tr>
            <tr v-if="!positions.length">
              <td colspan="8" class="empty-state">当前没有已领取待施工的返工单</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <ReworkOrderDetail :order="activeOrder" @close="activeOrder = null" @changed="onChanged" />
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'

import { fetchReworkOrder, fetchStartable } from '@/api/backend-service'
import ReworkOrderDetail from '@/components/ReworkOrderDetail.vue'
import WorkbenchView from '@/views/WorkbenchView.vue'
import type { ReworkOrder, StartablePosition } from '@/data/types'

const positions = ref<StartablePosition[]>([])
const activeOrder = ref<ReworkOrder | null>(null)

async function loadStartable() {
  positions.value = await fetchStartable()
}

async function openOrder(id: number) {
  activeOrder.value = await fetchReworkOrder(id)
}

async function onChanged() {
  if (activeOrder.value) {
    activeOrder.value = await fetchReworkOrder(activeOrder.value.id)
  }
  await loadStartable()
}

onMounted(loadStartable)
</script>

<style scoped>
.stack-view { display: grid; gap: 22px; }
.startable-wrap {
  background: #fff;
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 16px;
}
.section-head { display: flex; justify-content: space-between; align-items: center; gap: 10px; }
.section-head h3 { margin: 0; }
.worker-badge {
  background: #dce9cc;
  color: #163e32;
  border-radius: 999px;
  padding: 2px 10px;
  font-size: 12px;
  font-weight: 700;
}
</style>
