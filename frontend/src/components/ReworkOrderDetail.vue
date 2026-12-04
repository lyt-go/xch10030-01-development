<template>
  <div v-if="order" class="modal-backdrop" data-testid="order-modal" @click.self="$emit('close')">
    <div class="modal order-modal">
      <header class="modal-head">
        <div>
          <h3>{{ order.返工单号 }} · {{ order.文物名称 }}（{{ order.部位 }}）</h3>
          <p class="muted small">
            状态：<strong>{{ order.status }}</strong> ｜ 签发：{{ order.签发人 }} {{ order.签发日期 }}
            ｜ 领用：{{ order.领用人 || '—' }} {{ order.领取日期 }}
          </p>
        </div>
        <button class="btn" type="button" @click="$emit('close')">关闭</button>
      </header>

      <p v-if="message" class="error-text" data-testid="order-message">{{ message }}</p>

      <!-- 指派凭证：领取当时固化，任何补记不得覆盖 -->
      <section v-if="order.领取快照" class="voucher" data-testid="claim-voucher">
        <h4>指派凭证（领取当时固化）</h4>
        <dl class="voucher-grid">
          <div><dt>检查部位</dt><dd>{{ order.领取快照.检查部位 }}</dd></div>
          <div><dt>裂纹位置</dt><dd>{{ order.领取快照.裂纹位置 }}</dd></div>
          <div><dt>领用人</dt><dd>{{ order.领取快照.领用人 }}</dd></div>
          <div><dt>领取时间</dt><dd>{{ order.领取快照.领取时间 }}</dd></div>
        </dl>
        <ul class="evidence-list">
          <li v-for="(ev, idx) in order.领取快照.证据" :key="idx">
            <span class="evidence-name">{{ ev.照片名称 }}</span>
            <span class="muted small">{{ ev.裂纹位置 }}</span>
            <span class="muted small">{{ ev.拍摄时间 }}</span>
          </li>
        </ul>
      </section>

      <section class="info-block">
        <h4>指派内容</h4>
        <dl class="voucher-grid">
          <div><dt>缺陷位置</dt><dd>{{ order.缺陷位置 }}</dd></div>
          <div><dt>缺陷描述</dt><dd>{{ order.缺陷描述 }}</dd></div>
          <div class="span-2"><dt>作业内容</dt><dd>{{ order.作业内容 }}</dd></div>
        </dl>
      </section>

      <!-- 证据链：迟到照片补记后追加，冲突位置高亮 -->
      <section class="info-block">
        <h4>证据链（{{ order.证据.length }}）</h4>
        <ul class="evidence-list">
          <li v-for="(ev, idx) in order.证据" :key="idx" :class="{ conflict: ev.位置冲突 }">
            <div class="evidence-line">
              <span class="evidence-name">{{ ev.照片名称 }}</span>
              <span class="tag">{{ ev.证据类型 }}</span>
              <span v-if="ev.位置冲突" class="conflict-tag">位置冲突</span>
            </div>
            <div class="muted small">所指裂纹位置：{{ ev.裂纹位置 }}</div>
            <div v-if="ev.情况说明" class="muted small">{{ ev.情况说明 }}</div>
            <div class="muted small">
              {{ ev.拍摄时间 ? `拍摄 ${ev.拍摄时间}` : '' }}
              {{ ev.补记时间 ? `｜ 补记 ${ev.补记时间} by ${ev.补记人}` : '' }}
            </div>
          </li>
        </ul>
      </section>

      <!-- 补做记录 -->
      <section v-if="order.补做记录" class="info-block" data-testid="repair-record">
        <h4>补做记录（{{ order.补做记录.交回时间 }} 交回）</h4>
        <dl class="voucher-grid">
          <div><dt>补做方法</dt><dd>{{ order.补做记录.补做方法 }}</dd></div>
          <div><dt>使用材料</dt><dd>{{ order.补做记录.使用材料 }}</dd></div>
          <div><dt>补做效果</dt><dd>{{ order.补做记录.补做效果 }}</dd></div>
          <div><dt>操作人</dt><dd>{{ order.补做记录.操作人 }}</dd></div>
        </dl>
      </section>

      <!-- 复验信息 -->
      <section v-if="order.复验结果" class="info-block">
        <h4>复验信息</h4>
        <p class="small">{{ order.复验结果 }} ｜ {{ order.复验人 }} ｜ {{ order.复验日期 }}</p>
      </section>

      <!-- 动作区 -->
      <section class="action-area">
        <!-- 待领取：领取工序 -->
        <form v-if="order.status === '待领取'" class="action-form" @submit.prevent="doClaim">
          <h4>领取工序</h4>
          <label><span>领用人（领取后仅其一人可施工）</span>
            <input v-model="claimWorker" data-testid="claim-worker" required placeholder="如：徐志强" />
          </label>
          <button class="btn primary" type="submit" data-testid="claim-submit">领取返工单</button>
        </form>

        <!-- 待施工：补记迟到照片 / 交回补做记录 -->
        <template v-if="order.status === '待施工'">
          <form class="action-form" @submit.prevent="doAppendEvidence">
            <h4>补记迟到照片</h4>
            <div class="form-grid">
              <label><span>照片名称</span>
                <input v-model="evidenceForm.照片名称" data-testid="ev-photo" required placeholder="EVID-LATE-xxx.jpg" />
              </label>
              <label><span>照片所指裂纹位置（与指派不同将标记冲突）</span>
                <input v-model="evidenceForm.裂纹位置" data-testid="ev-crack" required />
              </label>
              <label><span>情况说明</span><input v-model="evidenceForm.情况说明" data-testid="ev-desc" /></label>
              <label><span>拍摄时间</span><input v-model="evidenceForm.拍摄时间" data-testid="ev-time" placeholder="2026-09-26 09:10" /></label>
            </div>
            <button class="btn" type="submit" data-testid="ev-submit">补记证据（不改指派）</button>
          </form>

          <form class="action-form" @submit.prevent="doSubmitRepair">
            <h4>交回补做记录</h4>
            <div class="form-grid">
              <label><span>补做方法</span>
                <input v-model="repairForm.补做方法" data-testid="repair-method" required />
              </label>
              <label><span>使用材料</span>
                <input v-model="repairForm.使用材料" data-testid="repair-material" required />
              </label>
              <label><span>补做效果</span>
                <input v-model="repairForm.补做效果" data-testid="repair-result" required />
              </label>
              <label><span>补做影像</span>
                <input v-model="repairForm.补做影像" data-testid="repair-image" />
              </label>
            </div>
            <button class="btn primary" type="submit" data-testid="repair-submit">交回并转待复验</button>
          </form>
        </template>

        <!-- 待复验：只重开本部位复验 -->
        <form v-if="order.status === '待复验'" class="action-form" @submit.prevent="doRecheck">
          <h4>部位复验（仅重开「{{ order.部位 }}」，其他部位结论不变）</h4>
          <label><span>复验人</span>
            <input v-model="recheckForm.复验人" data-testid="recheck-inspector" required />
          </label>
          <label><span>复验意见</span>
            <input v-model="recheckForm.复验意见" data-testid="recheck-opinion" />
          </label>
          <div class="button-row">
            <button class="btn primary" type="submit" data-testid="recheck-pass"
                    @click="recheckForm.复验通过 = true">复验通过（办结）</button>
            <button class="btn" type="submit" data-testid="recheck-fail"
                    @click="recheckForm.复验通过 = false">复验不通过（退回施工）</button>
          </div>
        </form>
      </section>

      <!-- 操作日志 -->
      <section class="info-block">
        <h4>操作日志</h4>
        <ol class="log-list">
          <li v-for="(log, idx) in order.操作日志" :key="idx">
            <span class="muted small">{{ log.时间 }}</span>
            <strong>{{ log.动作 }}</strong>
            <span class="small">{{ log.操作人 }}</span>
            <span class="muted small">{{ log.说明 }}</span>
          </li>
        </ol>
      </section>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, ref, watch } from 'vue'

import {
  appendReworkEvidence,
  claimReworkOrder,
  recheckReworkOrder,
  submitReworkRepair,
} from '@/api/backend-service'
import type { ReworkOrder } from '@/data/types'

const props = defineProps<{ order: ReworkOrder | null }>()
const emit = defineEmits<{
  (event: 'close'): void
  (event: 'changed'): void
}>()

const message = ref('')
const claimWorker = ref('')
const evidenceForm = reactive({ 照片名称: '', 裂纹位置: '', 情况说明: '', 拍摄时间: '' })
const repairForm = reactive({ 补做方法: '', 使用材料: '', 补做效果: '', 补做影像: '' })
const recheckForm = reactive({ 复验通过: true, 复验意见: '', 复验人: '' })

watch(
  () => props.order?.id,
  () => {
    message.value = ''
  },
)

async function guard(result: { ok: boolean; message: string }) {
  if (!result.ok) {
    message.value = result.message
    return false
  }
  message.value = ''
  emit('changed')
  return true
}

async function doClaim() {
  if (!props.order) return
  await guard(await claimReworkOrder(props.order.id, claimWorker.value))
}

async function doAppendEvidence() {
  if (!props.order) return
  await guard(await appendReworkEvidence(props.order.id, {
    ...evidenceForm,
    来源: '事后补传',
    操作人: props.order.领用人,
  }))
}

async function doSubmitRepair() {
  if (!props.order) return
  await guard(await submitReworkRepair(props.order.id, {
    ...repairForm,
    操作人: props.order.领用人,
  }))
}

async function doRecheck() {
  if (!props.order) return
  await guard(await recheckReworkOrder(props.order.id, { ...recheckForm }))
}
</script>

<style scoped>
.order-modal { width: min(760px, 100%); }
.modal-head { display: flex; justify-content: space-between; gap: 12px; align-items: flex-start; }
.modal-head h3 { margin: 0 0 4px; font-size: 18px; }
.small { font-size: 12px; }
.muted { color: var(--muted); }
.voucher {
  border: 2px solid #175849;
  background: #f2f7f4;
  border-radius: 10px;
  padding: 12px 14px;
  margin: 12px 0;
}
.voucher h4 { margin: 0 0 8px; color: #175849; }
.info-block { margin: 14px 0; }
.info-block h4 { margin: 0 0 8px; font-size: 14px; }
.voucher-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px 16px; margin: 0; }
.voucher-grid .span-2 { grid-column: span 2; }
.voucher-grid dt { font-size: 12px; color: var(--muted); }
.voucher-grid dd { margin: 2px 0 0; font-size: 13px; }
.evidence-list { list-style: none; margin: 6px 0 0; padding: 0; display: grid; gap: 6px; }
.evidence-list li {
  background: #fff;
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 7px 10px;
  font-size: 13px;
  display: grid;
  gap: 2px;
}
.evidence-list li.conflict { border-color: #fca5a5; background: #fef2f2; }
.evidence-line { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.evidence-name { font-weight: 600; }
.tag { background: #e6ede7; color: #344e40; font-size: 11px; padding: 1px 8px; border-radius: 999px; }
.conflict-tag { background: #dc2626; color: #fff; font-size: 11px; padding: 1px 8px; border-radius: 999px; }
.action-area { border-top: 2px solid var(--border); padding-top: 12px; display: grid; gap: 14px; }
.action-form { background: #f6f8fb; border: 1px solid var(--border); border-radius: 10px; padding: 12px; }
.action-form h4 { margin: 0 0 8px; font-size: 14px; }
.action-form label { display: block; margin-bottom: 8px; }
.action-form label span { display: block; font-size: 12px; color: var(--muted); margin-bottom: 3px; }
.action-form input { width: 100%; padding: 8px; border: 1px solid #9eafa4; border-radius: 6px; font: inherit; }
.form-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px 12px; }
.button-row { display: flex; gap: 10px; flex-wrap: wrap; }
.log-list { margin: 0; padding-left: 18px; display: grid; gap: 6px; }
.log-list li { display: flex; gap: 10px; flex-wrap: wrap; align-items: baseline; font-size: 13px; }
@media (max-width: 720px) {
  .voucher-grid, .form-grid { grid-template-columns: 1fr; }
  .voucher-grid .span-2 { grid-column: span 1; }
}
</style>
