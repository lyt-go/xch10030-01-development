<template>
  <div class="stack-view">
    <WorkbenchView module-key="restore_accept" />
    <section class="compare-wrap">
      <PartComparison :accept-rows="acceptRows" @open-order="openOrder" ref="compareRef" />
    </section>
    <ReworkOrderDetail :order="activeOrder" @close="activeOrder = null" @changed="onChanged" />
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'

import { fetchAcceptList, fetchReworkOrder } from '@/api/backend-service'
import PartComparison from '@/components/PartComparison.vue'
import ReworkOrderDetail from '@/components/ReworkOrderDetail.vue'
import WorkbenchView from '@/views/WorkbenchView.vue'
import type { EntryRow, ReworkOrder } from '@/data/types'

const acceptRows = ref<EntryRow[]>([])
const activeOrder = ref<ReworkOrder | null>(null)
const compareRef = ref<InstanceType<typeof PartComparison> | null>(null)

async function openOrder(id: number) {
  activeOrder.value = await fetchReworkOrder(id)
}

async function onChanged() {
  if (activeOrder.value) {
    activeOrder.value = await fetchReworkOrder(activeOrder.value.id)
  }
  acceptRows.value = await fetchAcceptList()
  await compareRef.value?.reload()
}

onMounted(async () => {
  acceptRows.value = await fetchAcceptList()
})
</script>

<style scoped>
.stack-view { display: grid; gap: 22px; }
.compare-wrap {
  background: #fff;
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 16px;
}
</style>
