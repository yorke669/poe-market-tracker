<script setup>
import { ref, reactive, computed, nextTick, inject } from 'vue'
import { getItems, createStrategy, updateStrategy, getCurrentPrice } from '../api'
import { useCurrency } from '../composables/useCurrency'

const props = defineProps({
  // null=新增；strategy_uuid=编辑（父组件加载好策略数据传 editingStrategy 也可）
  editing: { type: String, default: null },
})
const emit = defineEmits(['saved', 'cancel'])

const { currency, unit, fmt, showToast } = useCurrency()

const itemsLib = ref([])
const loading = ref(false)
const submitting = ref(false)

// 策略信息
const form = reactive({
  name: '',
  category: 'Boss策略',
  description: '',
  author: 'admin',
  wiki_url: '',
})

// 支出 / 收入（从物品库选）
const costs = ref([])     // { item_uuid, name_en, name_cn, quantity }
const incomes = ref([])   // { item_uuid, name_en, name_cn, quantity, quantity_is_percent }

// 物品价格缓存（用于收益预览）
const priceCache = reactive({})

const allCategories = ['Boss策略', '刷图策略', '做装策略', '其他']
const isEdit = computed(() => !!props.editing)

// 抽屉选择器状态：showPicker=null(关)/'cost'(支出)/'income'(收入)；selectedUuids=勾选集合
const showPicker = ref(null)
const selectedUuids = ref([])
const pickerSearch = ref('')

function openPicker(mode) {
  showPicker.value = mode
  selectedUuids.value = []
  pickerSearch.value = ''
}

function closePicker() {
  showPicker.value = null
  selectedUuids.value = []
  pickerSearch.value = ''
}

// 抽屉中可选的物品：排除已在对应列表里的
function pickerAvailable() {
  const used = new Set((showPicker.value === 'cost' ? costs.value : incomes.value).map((i) => i.item_uuid))
  let list = itemsLib.value.filter((i) => !used.has(i.item_uuid))
  const k = pickerSearch.value.trim().toLowerCase()
  if (k) list = list.filter((i) => (i.name_cn || '').toLowerCase().includes(k) || (i.name_en || '').toLowerCase().includes(k))
  return list
}

function toggleSelect(uuid) {
  const idx = selectedUuids.value.indexOf(uuid)
  if (idx >= 0) selectedUuids.value.splice(idx, 1)
  else selectedUuids.value.push(uuid)
}

function isSelected(uuid) {
  return selectedUuids.value.includes(uuid)
}

// 批量添加选中物品到当前模式列表
function addSelected() {
  if (selectedUuids.value.length === 0) { showToast('请至少选择一个物品', true); return }
  const mode = showPicker.value
  const target = mode === 'cost' ? costs.value : incomes.value
  for (const uuid of selectedUuids.value) {
    const item = itemsLib.value.find((i) => i.item_uuid === uuid)
    if (!item) continue
    if (mode === 'cost') {
      target.push({ item_uuid: item.item_uuid, name_en: item.name_en, name_cn: item.name_cn || item.name_en, quantity: 1 })
    } else {
      // 收入物品：掉率从 item.drop_rate 自动带出
      target.push({
        item_uuid: item.item_uuid,
        name_en: item.name_en,
        name_cn: item.name_cn || item.name_en,
        quantity: item.drop_rate != null ? item.drop_rate : 0.1,
        quantity_is_percent: true,
      })
    }
    fetchPrice(item.name_en)
  }
  closePicker()
}

function removeAt(arr, idx) { arr.splice(idx, 1) }

async function fetchPrice(nameEn) {
  if (priceCache[nameEn] !== undefined) return
  try {
    const p = await getCurrentPrice(nameEn, 'en')
    priceCache[nameEn] = { chaos: p.price_chaos, divine: p.price_divine }
  } catch (e) {
    priceCache[nameEn] = null
  }
}

function itemPrice(nameEn) {
  const p = priceCache[nameEn]
  return p ? p[currency.value] : null
}

function subTotal(it) {
  const v = itemPrice(it.name_en)
  return v == null ? null : v * it.quantity
}

const costSum = computed(() =>
  costs.value.reduce((a, it) => { const s = subTotal(it); return s == null ? a : a + s }, 0)
)
const incomeSum = computed(() =>
  incomes.value.reduce((a, it) => { const s = subTotal(it); return s == null ? a : a + s }, 0)
)
const profit = computed(() => incomeSum.value - costSum.value)

// 编辑模式：从策略数据反解出 form + costs/incomes
function applyStrategy(s) {
  form.name = s.name
  form.category = s.category
  form.description = s.description || ''
  form.author = s.author || 'admin'
  form.wiki_url = s.wiki_url || ''
  costs.value = (s.items || []).filter((i) => i.is_input).map((i) => ({
    item_uuid: i.item_uuid,
    name_en: i.query_name_en,
    name_cn: i.query_name_cn || i.item_name,
    quantity: i.quantity,
  }))
  incomes.value = (s.items || []).filter((i) => !i.is_input).map((i) => ({
    item_uuid: i.item_uuid,
    name_en: i.query_name_en,
    name_cn: i.query_name_cn || i.item_name,
    quantity: i.quantity,
    quantity_is_percent: i.quantity_is_percent,
  }))
  ;[...costs.value, ...incomes.value].forEach((i) => fetchPrice(i.name_en))
}

// 父组件通过 ref.startEdit 调用时填充
function startEdit(s) {
  if (s) applyStrategy(s)
}

async function submit() {
  if (!form.name.trim()) { showToast('请输入策略名称', true); return }
  if (costs.value.length === 0 && incomes.value.length === 0) { showToast('请至少添加一个支出或收入物品', true); return }
  submitting.value = true
  try {
    const items = [
      ...costs.value.map((i) => ({ item_uuid: i.item_uuid, quantity: i.quantity, quantity_is_percent: false, is_input: true })),
      ...incomes.value.map((i) => ({ item_uuid: i.item_uuid, quantity: i.quantity, quantity_is_percent: i.quantity_is_percent, is_input: false })),
    ]
    if (isEdit.value) {
      await updateStrategy(props.editing, { ...form, items })
      showToast(`策略「${form.name}」已更新`)
    } else {
      await createStrategy({ ...form, items })
      showToast(`策略「${form.name}」创建成功`)
    }
    emit('saved')
  } catch (e) {
    showToast((isEdit.value ? '更新失败: ' : '创建失败: ') + e.message, true)
  }
  submitting.value = false
}

function cancel() { emit('cancel') }

// 初始化加载物品库
async function loadItems() {
  try { itemsLib.value = await getItems() } catch (e) { showToast('加载物品库失败: ' + e.message, true) }
}

defineExpose({ startEdit })
loadItems()
</script>

<template>
  <div class="strategy-form">
    <!-- 策略信息 -->
    <div class="card">
      <h2>{{ isEdit ? '编辑策略' : '新增策略' }}</h2>
      <div class="form-grid">
        <div class="field">
          <label>策略名称 *</label>
          <input v-model="form.name" class="input" placeholder="如：85贤主" />
        </div>
        <div class="field">
          <label>分类</label>
          <select v-model="form.category" class="input">
            <option v-for="c in allCategories" :key="c" :value="c">{{ c }}</option>
          </select>
        </div>
        <div class="field full">
          <label>描述</label>
          <textarea v-model="form.description" class="input" rows="2" placeholder="策略说明"></textarea>
        </div>
      </div>
    </div>

    <div class="create-grid">
      <!-- 支出 -->
      <div class="card section cost">
        <h2 style="color:var(--red)">支出（成本）</h2>
        <div class="picker">
          <button class="btn ghost" @click="openPicker('cost')">＋ 从物品库选择（可多选）</button>
          <span v-if="costs.length" class="picker-count">{{ costs.length }} 项</span>
        </div>
        <div v-if="costs.length === 0" class="empty-tip">暂无支出物品</div>
        <div v-for="(it, idx) in costs" :key="it.item_uuid" class="item-row">
          <span class="item-name">{{ it.name_cn }}</span>
          <span class="item-en">{{ it.name_en }}</span>
          <div class="qty">
            <span>数量</span>
            <input v-model.number="it.quantity" type="number" min="0" step="any" class="input small" />
          </div>
          <span class="sub">× {{ fmt(itemPrice(it.name_en)) }} = <b>{{ fmt(subTotal(it)) }}</b> {{ unit }}</span>
          <button class="del" @click="removeAt(costs, idx)">✕</button>
        </div>
        <div class="row-total">支出合计：<b style="color:var(--red)">{{ fmt(costSum) }} {{ unit }}</b></div>
      </div>

      <!-- 收入 -->
      <div class="card section income">
        <h2 style="color:var(--green)">收入</h2>
        <div class="picker">
          <button class="btn ghost" @click="openPicker('income')">＋ 从物品库选择（可多选）</button>
          <span v-if="incomes.length" class="picker-count">{{ incomes.length }} 项</span>
        </div>
        <div v-if="incomes.length === 0" class="empty-tip">暂无收入物品</div>
        <div v-for="(it, idx) in incomes" :key="it.item_uuid" class="item-row">
          <span class="item-name">{{ it.name_cn }}</span>
          <span class="item-en">{{ it.name_en }}</span>
          <div class="qty">
            <span>数量/掉率</span>
            <input v-model.number="it.quantity" type="number" min="0" step="any" class="input small" />
            <label class="pct"><input v-model="it.quantity_is_percent" type="checkbox" /> %</label>
          </div>
          <span class="sub">× {{ fmt(itemPrice(it.name_en)) }} = <b>{{ fmt(subTotal(it)) }}</b> {{ unit }}</span>
          <button class="del" @click="removeAt(incomes, idx)">✕</button>
        </div>
        <div class="row-total">收入合计：<b style="color:var(--green)">{{ fmt(incomeSum) }} {{ unit }}</b></div>
      </div>
    </div>

    <!-- 提交 -->
    <div class="card submit-bar">
      <div class="summary">
        <span>支出 <b style="color:var(--red)">{{ fmt(costSum) }} {{ unit }}</b></span>
        <span>收入 <b style="color:var(--green)">{{ fmt(incomeSum) }} {{ unit }}</b></span>
        <span>净利润 <b :style="{ color: profit >= 0 ? 'var(--green)' : 'var(--red)' }">{{ profit >= 0 ? '+' : '' }}{{ fmt(profit) }} {{ unit }}</b></span>
      </div>
      <div class="bar-actions">
        <button class="btn ghost" :disabled="submitting" @click="cancel">取消</button>
        <button class="btn" :disabled="submitting" @click="submit">
          {{ submitting ? '提交中...' : (isEdit ? '✓ 保存修改' : '✓ 创建策略') }}
        </button>
      </div>
    </div>

    <!-- 物品库多选 Modal 浮框 -->
    <transition name="fade">
      <div v-if="showPicker" class="modal-overlay" @click.self="closePicker">
        <div class="modal-box">
          <div class="modal-header">
            <h3>{{ showPicker === 'cost' ? '选择支出物品' : '选择收入物品' }}</h3>
            <button class="del" @click="closePicker">✕</button>
          </div>
          <div class="modal-search">
            <input v-model="pickerSearch" class="input" placeholder="搜索物品..." />
          </div>
          <div class="modal-list">
            <label v-for="i in pickerAvailable()" :key="i.item_uuid" class="modal-item" :class="{ checked: isSelected(i.item_uuid) }">
              <input type="checkbox" :checked="isSelected(i.item_uuid)" @change="toggleSelect(i.item_uuid)" />
              <div class="mi-main">
                <span class="mi-name">{{ i.name_cn || i.name_en }}</span>
                <span class="mi-en">{{ i.name_en }}</span>
              </div>
              <span v-if="showPicker === 'income' && i.drop_rate != null" class="mi-rate">掉率 {{ i.drop_rate * 100 }}%</span>
            </label>
            <div v-if="pickerAvailable().length === 0" class="empty-tip">没有可选物品</div>
          </div>
          <div class="modal-footer">
            <span class="picker-count">已选 {{ selectedUuids.length }} 项</span>
            <button class="btn" :disabled="selectedUuids.length === 0" @click="addSelected">
              {{ showPicker === 'cost' ? '加入支出' : '加入收入' }}
            </button>
          </div>
        </div>
      </div>
    </transition>
  </div>
</template>

<style scoped>
.form-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
.field { display: flex; flex-direction: column; gap: 6px; }
.field.full { grid-column: 1 / -1; }
.field label { color: var(--text-dim); font-size: 12px; }
.input {
  background: var(--bg-3); border: 1px solid var(--border); color: var(--text);
  padding: 8px 12px; border-radius: 6px; font-size: 13px; outline: none;
}
.input:focus { border-color: var(--accent); }
.input.small { width: 90px; padding: 5px 8px; }
.card h2 { font-size: 15px; margin-bottom: 12px; }
.create-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
@media (max-width: 960px) { .create-grid { grid-template-columns: 1fr; } }
.section.cost { border-left: 3px solid var(--red); }
.section.income { border-left: 3px solid var(--green); }
.picker { display: flex; align-items: center; gap: 10px; margin-bottom: 12px; }
.picker-count { color: var(--text-dim); font-size: 12px; }
.empty-tip { color: var(--text-dim); font-size: 12px; padding: 8px 0; }
.item-row {
  display: flex; align-items: center; gap: 10px; flex-wrap: wrap;
  padding: 8px 0; border-bottom: 1px solid rgba(42,46,58,.5);
}
.item-name { font-weight: 600; color: var(--text-bright); min-width: 90px; }
.item-en { color: var(--text-dim); font-size: 11px; }
.qty { display: flex; align-items: center; gap: 6px; color: var(--text-dim); font-size: 12px; }
.pct { display: flex; align-items: center; gap: 3px; cursor: pointer; }
.sub { color: var(--text-dim); font-size: 12px; margin-left: auto; }
.sub b { color: var(--text-bright); }
.del { background: none; border: none; color: var(--text-dim); cursor: pointer; font-size: 16px; }
.del:hover { color: var(--red); }
.row-total { text-align: right; padding: 10px 0 0; font-size: 13px; color: var(--text-dim); }
.submit-bar { display: flex; justify-content: space-between; align-items: center; }
.summary { display: flex; gap: 24px; font-size: 14px; }
.bar-actions { display: flex; gap: 10px; }

/* 物品库多选 Modal 浮框 */
.modal-overlay {
  position: fixed; inset: 0; background: rgba(0,0,0,.5); z-index: 200;
  display: flex; align-items: center; justify-content: center;
  padding: 24px;
}
.modal-box {
  width: 100%; max-width: 520px; max-height: 80vh;
  background: var(--bg-2); border: 1px solid var(--border); border-radius: 12px;
  box-shadow: 0 16px 48px rgba(0,0,0,.5);
  display: flex; flex-direction: column;
}
.modal-header {
  display: flex; justify-content: space-between; align-items: center;
  padding: 16px 20px; border-bottom: 1px solid var(--border);
}
.modal-header h3 { font-size: 15px; color: var(--text-bright); }
.modal-search { padding: 12px 20px; }
.modal-search .input { width: 100%; }
.modal-list { flex: 1; overflow-y: auto; padding: 0 12px 12px; }
.modal-item {
  display: flex; align-items: center; gap: 10px;
  padding: 10px 8px; border-radius: 8px; cursor: pointer; transition: background .15s;
}
.modal-item:hover { background: var(--bg-3); }
.modal-item.checked { background: linear-gradient(135deg, rgba(200,161,92,.16), rgba(200,161,92,.05)); }
.modal-item input { accent-color: var(--accent); }
.mi-main { display: flex; flex-direction: column; gap: 2px; flex: 1; }
.mi-name { color: var(--text-bright); font-size: 13px; font-weight: 600; }
.mi-en { color: var(--text-dim); font-size: 11px; }
.mi-rate { color: var(--green); font-size: 11px; white-space: nowrap; }
.modal-footer {
  display: flex; justify-content: space-between; align-items: center;
  padding: 14px 20px; border-top: 1px solid var(--border);
}

.fade-enter-active, .fade-leave-active { transition: opacity .2s; }
.fade-enter-from, .fade-leave-to { opacity: 0; }
</style>
