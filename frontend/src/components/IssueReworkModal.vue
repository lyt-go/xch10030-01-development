<template>
  <div class="modal-backdrop" data-testid="issue-modal" @click.self="$emit('close')">
    <form class="modal" @submit.prevent="submit">
      <h3>依据验收结论签发分部位返工单</h3>
      <p class="muted small">
        仅可对验收结论为「补做」的部位签发；已通过且无返工历史的部位会被拦截，
        同一部位前单未办结时不能重复签发。
      </p>
      <p v-if="message" class="error-text">{{ message }}</p>

      <label class="create-field">
        <span>验收记录</span>
        <select v-model.number="form.验收记录id" data-testid="issue-accept" required @change="onAcceptChange">
          <option :value="0" disabled>请选择验收记录</option>
          <option v-for="row in acceptRows" :key="row.id" :value="Number(row.id)">
            #{{ row.id }} {{ row['关联方案'] }}（{{ row.status }}）
          </option>
        </select>
      </label>

      <label class="create-field">
        <span>返工部位（取自已登记的分部位结论）</span>
        <select v-model="form.部位" data-testid="issue-part" required @change="onPartChange">
          <option value="" disabled>请选择部位</option>
          <option v-for="part in availableParts" :key="part.部位" :value="part.部位">
            {{ part.部位 }} — 结论：{{ part.结论 }}
          </option>
        </select>
      </label>

      <label class="create-field">
        <span>缺陷位置</span>
        <input v-model="form.缺陷位置" data-testid="issue-position" required />
      </label>
      <label class="create-field">
        <span>作业内容</span>
        <input v-model="form.作业内容" data-testid="issue-work" required />
      </label>
      <label class="create-field">
        <span>缺陷描述（可留空，默认带入检查情况）</span>
        <input v-model="form.缺陷描述" data-testid="issue-desc" />
      </label>
      <label class="create-field">
        <span>签发人</span>
        <input v-model="form.签发人" data-testid="issue-issuer" required />
      </label>

      <div class="page-actions">
        <button class="btn" type="button" @click="$emit('close')">取消</button>
        <button class="btn primary" type="submit" data-testid="issue-submit">确认签发</button>
      </div>
    </form>
  </div>
</template>

<script setup lang="ts">
import { computed, reactive, ref } from 'vue'

import { issueReworkOrder } from '@/api/backend-service'
import type { EntryRow, PartComparisonItem } from '@/data/types'

const props = defineProps<{ acceptRows: EntryRow[]; comparison: PartComparisonItem[] }>()
const emit = defineEmits<{ (event: 'close'): void; (event: 'issued'): void }>()

const message = ref('')
const form = reactive({
  验收记录id: 0,
  部位: '',
  缺陷位置: '',
  作业内容: '',
  缺陷描述: '',
  签发人: '',
})

const availableParts = computed(() =>
  props.comparison.filter((item) => item.验收记录id === form.验收记录id),
)

function onAcceptChange() {
  form.部位 = ''
  form.缺陷位置 = ''
}

function onPartChange() {
  const part = availableParts.value.find((item) => item.部位 === form.部位)
  if (part && !form.缺陷位置) form.缺陷位置 = part.裂纹位置
}

async function submit() {
  message.value = ''
  const result = await issueReworkOrder({ ...form })
  if (!result.ok) {
    message.value = result.message
    return
  }
  emit('issued')
}
</script>
