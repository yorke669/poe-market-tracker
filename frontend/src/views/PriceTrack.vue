<script setup>
import { ref, computed } from 'vue'
import { getCurrentPrice, getPriceHistory } from '../api'
import { useCurrency } from '../composables/useCurrency'
import TrendChart from '../components/TrendChart.vue'

const { currency, unit, fmt, showToast } = useCurrency()

const query = ref('')
const result = ref(null)   // 当前价
const history = ref([])    // history points
const series = ref([])
const loading = ref(false)

async function track() {
  const name = query.value.trim()
  if (!name) { showToast('请输入物品英文名', true); return }
  loading.value = true
  result.value = null
  history.value = []
  series.value = []
  try {
    result.value = await getCurrentPrice(name, 'en')
    try { history.value = (await getPriceHistory(name, 'en', 7)).points || [] } catch (e) { history.value = [] }
    if (history.value.length >= 2) {
      const field = currency.value === 'divine' ? 'price_divine' : 'price_chaos'
      series.value = [{ name, color: '#c8a15c', data: history.value.map((p) => p[field]).filter((v) => v != null) }]
    }
  } catch (e) {
    result.value = null
    showToast(`${name} 暂无价格数据（${e.message}），可在管理后台校验名称或先刷新价格`, true)
  }
  loading.value = false
}

const otherUnit = computed(() => (currency.value === 'divine' ? 'chaos' : 'divine'))

// 后端 PriceRsp 字段为 price_chaos / price_divine
function curVal() { return currency.value === 'divine' ? result.value?.price_divine : result.value?.price_chaos }
function otherVal() { return currency.value === 'divine' ? result.value?.price_chaos : result.value?.price_divine }
</script>

<template>
  <div class="container">
    <div class="page-title">
      <div>
        <h1>价格追踪</h1>
        <p>查询物品当前价与历史走势（en 国际服）</p>
      </div>
    </div>

    <div class="price-search">
      <input
        class="search-input" v-model="query" type="text"
        placeholder="输入物品英文名，如 Reality Fragment，回车查询"
        @keydown.enter="track"
      />
      <button class="btn" :disabled="loading" @click="track">{{ loading ? '查询中...' : '查询' }}</button>
    </div>

    <template v-if="result">
      <div class="price-overview">
        <div class="stat-card"><div class="label">物品</div><div class="value" style="font-size:18px">{{ result.item_name_en }}</div><div class="sub">{{ result.item_name_cn || '' }}</div></div>
        <div class="stat-card"><div class="label">当前价</div><div class="value">{{ fmt(curVal()) }} {{ unit }}</div><div class="sub">另一货币 {{ fmt(otherVal()) }}</div></div>
        <div class="stat-card"><div class="label">汇率</div><div class="value" style="color:var(--divine)">1 = {{ fmt(result.chaos_per_divine) }}</div><div class="sub">Divine / Chaos</div></div>
        <div class="stat-card"><div class="label">更新时间</div><div class="value" style="font-size:16px">{{ (result.recorded_at || '').slice(0, 16) }}</div><div class="sub">server={{ result.server }}</div></div>
      </div>
      <div class="card">
        <h2 style="font-size:16px;color:var(--text-bright);margin-bottom:14px;display:flex;align-items:center;gap:8px">
          <span style="color:var(--accent)">◉</span> 近 7 天价格走势
        </h2>
        <TrendChart :series="series" />
        <div v-if="history.length < 2" class="loading-tip">历史数据不足</div>
      </div>
    </template>
    <div v-else-if="!loading" class="card" style="text-align:center;color:var(--text-dim)">输入物品英文名查询当前价与历史走势</div>
  </div>
</template>

<style scoped>
.price-search { display: flex; gap: 10px; margin-bottom: 18px; flex-wrap: wrap; align-items: center; }
.search-input {
  flex: 1; min-width: 260px; background: var(--bg-3); border: 1px solid var(--border);
  color: var(--text); padding: 10px 14px; border-radius: 8px; font-size: 14px; outline: none;
}
.search-input:focus { border-color: var(--accent); }
.price-overview { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; margin-bottom: 18px; }
</style>
