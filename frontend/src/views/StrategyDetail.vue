<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getStrategy, getItem, getCurrentPrice, getPriceHistoryBatch, refreshPrices } from '../api'
import { useCurrency } from '../composables/useCurrency'
import TrendChart from '../components/TrendChart.vue'

const { currency, server, unit, fmt, showToast } = useCurrency()
const route = useRoute()
const router = useRouter()

const strategy = ref(null)
const loading = ref(true)
const prices = ref({}) // query_name_en -> { chaos, divine, rate }
const refreshing = ref(false)
const trendSeries = ref([])
const trendDays = ref(7)            // 趋势天数：7 / 15 / 30
const hiddenTrend = ref({})         // 图例隐藏：query_name_en -> true
const trendLoading = ref(false)

// 物品详情抽屉
const itemDrawer = ref(false)
const itemInfo = ref(null)
const itemLoading = ref(false)

async function openItemDrawer(it) {
  if (!it.item_uuid) { showToast('该物品缺少 item_uuid', true); return }
  itemDrawer.value = true
  itemInfo.value = null
  itemLoading.value = true
  try {
    itemInfo.value = await getItem(it.item_uuid)
  } catch (e) {
    showToast('加载物品信息失败: ' + e.message, true)
  }
  itemLoading.value = false
}

function closeItemDrawer() {
  itemDrawer.value = false
  itemInfo.value = null
}

const costs = computed(() => (strategy.value?.items || []).filter((i) => i.is_input))
const incomes = computed(() => (strategy.value?.items || []).filter((i) => !i.is_input))

function priceOf(it) { return prices.value[it.query_name_en] || null }

function fmtTime(t) {
  if (!t) return '未同步'
  const d = new Date(t)
  const pad = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`
}

function toggleTrend(key) {
  hiddenTrend.value[key] = !hiddenTrend.value[key]
}
function subTotal(it) {
  const p = priceOf(it)
  if (!p) return null
  const v = p[currency.value]
  return v == null ? null : v * it.quantity
}
function sumOf(items) {
  return items.reduce((acc, it) => {
    const v = subTotal(it)
    return v == null ? acc : acc + v
  }, 0)
}
const costSum = computed(() => sumOf(costs.value))
const incomeSum = computed(() => sumOf(incomes.value))
const profit = computed(() => incomeSum.value - costSum.value)

async function loadDetail() {
  const uuid = route.params.strategyUuid
  if (uuid == null) { goList(); return }
  loading.value = true
  try {
    strategy.value = await getStrategy(uuid, server.value)
  } catch (e) {
    showToast('加载策略失败: ' + e.message, true)
  }
  loading.value = false
  if (strategy.value) await loadPrices()
}

async function loadPrices() {
  const items = strategy.value?.items || []
  prices.value = {}
  await Promise.all(items.map(async (it) => {
    try {
      const p = await getCurrentPrice(it.query_name_en, server.value)
      prices.value[it.query_name_en] = { chaos: p.price_chaos, divine: p.price_divine, rate: p.chaos_per_divine }
    } catch (e) { prices.value[it.query_name_en] = null }
  }))
  await buildTrend()
}

async function buildTrend() {
  const items = strategy.value?.items || []
  const palette = ['#5bc0de', '#c8a15c', '#a78bdb', '#f08080', '#7fc97f', '#e6c14b', '#d96e84', '#5fa1e6', '#7fc97f', '#c792ea']
  const field = currency.value === 'divine' ? 'price_divine' : 'price_chaos'
  trendLoading.value = true
  try {
    // 策略物品是动态的：以策略当前全部 items 为准，逐个（按 item_uuid 匹配）组装趋势
    const uuids = items.map((it) => it.item_uuid).filter(Boolean)
    const res = await getPriceHistoryBatch(uuids, server.value, trendDays.value)
    const byUuid = new Map((res.items || []).map((it) => [it.item_uuid, it]))
    trendSeries.value = items.map((src, idx) => {
      const hit = src.item_uuid ? byUuid.get(src.item_uuid) : undefined
      return {
        name: src.item_name,
        key: src.query_name_en,
        color: palette[idx % palette.length],
        data: (hit ? hit.points : []).map((pt) => pt[field] != null ? pt[field] : null),
      }
    })
  } catch (e) {
    trendSeries.value = []
    showToast('加载趋势失败: ' + e.message, true)
  }
  trendLoading.value = false
}

function setTrendDays(d) {
  trendDays.value = d
  hiddenTrend.value = {}
  buildTrend()
}

async function refreshStrategy() {
  if (!strategy.value) return
  refreshing.value = true
  try {
    const r = await refreshPrices(server.value, strategy.value.strategy_uuid)
    showToast(`刷新完成：成功 ${r.succeeded} / 失败 ${r.failed}`)
    await loadPrices()
  } catch (e) { showToast('刷新失败: ' + e.message, true) }
  refreshing.value = false
}

function goList() { router.push('/') }

watch(() => route.params.strategyUuid, () => { loadDetail() })
watch(server, () => { if (strategy.value) loadDetail() })
onMounted(loadDetail)
</script>

<template>
  <div class="container" v-if="strategy">
    <div class="detail-header">
      <div class="back" @click="goList">← 返回策略列表</div>
      <h1>{{ strategy.name }}</h1>
      <div class="desc">{{ strategy.description || '' }}</div>
      <div class="actions">
        <span class="cat-tag" style="font-size:11px">{{ strategy.category }}</span>
        <span style="color:var(--text-dim);font-size:12px">作者: {{ strategy.author || '-' }}</span>
        <button class="btn" style="margin-left:auto" :disabled="refreshing" @click="refreshStrategy">
          {{ refreshing ? '刷新中...' : '↻ 刷新价格' }}
        </button>
      </div>
    </div>

    <div class="detail-grid">
      <div>
        <div class="section-card cost">
          <div class="section-head">
            <div class="section-title"><span class="ico">↑</span>成本</div>
            <div class="section-total">合计 <b>{{ fmt(costSum) }} {{ unit }}</b></div>
          </div>
          <table class="item-table">
            <thead><tr><th>物品</th><th>数量/掉率</th><th>单价</th><th>小计</th><th>同步时间</th></tr></thead>
            <tbody>
              <tr v-for="it in costs" :key="it.query_name_en" class="item-row-click" @click="openItemDrawer(it)">
                <td>
                  <div class="item-name">
                    <span class="item-ico">{{ it.item_name ? it.item_name[0] : '?' }}</span>
                    <div>
                      <div class="item-link">{{ it.item_name }}</div>
                      <div style="color:var(--text-dim);font-size:11px">{{ it.query_name_en }}</div>
                    </div>
                  </div>
                </td>
                <td>{{ it.quantity }}{{ it.quantity_is_percent ? '%' : '' }}</td>
                <td>
                  <span v-if="!priceOf(it)" class="price-none">未入库</span>
                  <span v-else class="price-cell">{{ fmt(priceOf(it)[currency]) }}</span>
                </td>
                <td>
                  <span v-if="subTotal(it) == null" class="price-none">-</span>
                  <span v-else class="price-cell">{{ fmt(subTotal(it)) }}</span>
                </td>
                <td class="sync-col">
                  <span v-if="it.last_sync_time" class="sync-val">{{ fmtTime(it.last_sync_time) }}</span>
                  <span v-else class="sync-none">未同步</span>
                </td>
              </tr>
              <tr v-if="costs.length === 0"><td class="empty-cell" colspan="5">无</td></tr>
            </tbody>
          </table>
        </div>

        <div class="section-card income">
          <div class="section-head">
            <div class="section-title"><span class="ico">↓</span>收入</div>
            <div class="section-total">合计 <b>{{ fmt(incomeSum) }} {{ unit }}</b></div>
          </div>
          <table class="item-table">
            <thead><tr><th>物品</th><th>数量/掉率</th><th>单价</th><th>小计</th><th>同步时间</th></tr></thead>
            <tbody>
              <tr v-for="it in incomes" :key="it.query_name_en" class="item-row-click" @click="openItemDrawer(it)">
                <td>
                  <div class="item-name">
                    <span class="item-ico">{{ it.item_name ? it.item_name[0] : '?' }}</span>
                    <div>
                      <div class="item-link">{{ it.item_name }}</div>
                      <div style="color:var(--text-dim);font-size:11px">{{ it.query_name_en }}</div>
                    </div>
                  </div>
                </td>
                <td>{{ it.quantity }}{{ it.quantity_is_percent ? '%' : '' }}</td>
                <td>
                  <span v-if="!priceOf(it)" class="price-none">未入库</span>
                  <span v-else class="price-cell">{{ fmt(priceOf(it)[currency]) }}</span>
                </td>
                <td>
                  <span v-if="subTotal(it) == null" class="price-none">-</span>
                  <span v-else class="price-cell">{{ fmt(subTotal(it)) }}</span>
                </td>
                <td class="sync-col">
                  <span v-if="it.last_sync_time" class="sync-val">{{ fmtTime(it.last_sync_time) }}</span>
                  <span v-else class="sync-none">未同步</span>
                </td>
              </tr>
              <tr v-if="incomes.length === 0"><td class="empty-cell" colspan="5">无</td></tr>
            </tbody>
          </table>
        </div>

        <div class="card">
          <div class="trend-head">
            <h2 style="font-size:16px;color:var(--text-bright);display:flex;align-items:center;gap:8px">
              <span style="color:var(--accent)">◉</span> 各物品价格趋势
            </h2>
            <div class="day-switch">
              <button :class="{ active: trendDays === 7 }" @click="setTrendDays(7)">7天</button>
              <button :class="{ active: trendDays === 15 }" @click="setTrendDays(15)">15天</button>
              <button :class="{ active: trendDays === 30 }" @click="setTrendDays(30)">30天</button>
            </div>
          </div>
          <div class="trend-legend">
            <span
              v-for="s in trendSeries"
              :key="s.key"
              class="legend-item"
              :class="{ dim: hiddenTrend[s.key] }"
              @click="toggleTrend(s.key)"
              style="display:inline-flex;align-items:center;gap:6px;font-size:12px;color:var(--text-dim)"
            >
              <span class="legend-dot" :style="{ background: s.color }"></span>{{ s.name }}
            </span>
            <span v-if="trendLoading" style="color:var(--text-dim);font-size:12px">加载中...</span>
            <span v-else-if="trendSeries.length === 0" style="color:var(--text-dim);font-size:12px">暂无趋势数据</span>
          </div>
          <TrendChart :series="trendSeries.filter((s) => !hiddenTrend[s.key])" />
        </div>
      </div>

      <div>
        <div class="card summary-card">
          <h2 style="font-size:16px;color:var(--text-bright);margin-bottom:14px;display:flex;align-items:center;gap:8px">
            <span style="color:var(--accent)">✧</span> 收益汇总
          </h2>
          <div class="summary-item"><span class="lbl">总成本</span><span class="val red">{{ fmt(costSum) }} {{ unit }}</span></div>
          <div class="summary-item"><span class="lbl">总收入</span><span class="val green">{{ fmt(incomeSum) }} {{ unit }}</span></div>
          <div class="summary-item"><span class="lbl">物品数</span><span class="val">{{ (strategy.items || []).length }}</span></div>
          <div class="summary-item"><span class="lbl">汇率快照</span><span class="val">{{ fmt(priceOf(strategy.items[0])?.rate ?? null) }}</span></div>
          <div class="summary-total">
            <span class="lbl">净利润</span>
            <span class="val" :class="profit >= 0 ? 'green' : 'red'">{{ profit >= 0 ? '+' : '' }}{{ fmt(profit) }} {{ unit }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
  <div v-else class="loading-tip">加载中...</div>

  <!-- 物品信息抽屉 -->
  <transition name="slide">
    <div v-if="itemDrawer" class="drawer-overlay" @click.self="closeItemDrawer">
      <div class="drawer">
        <div class="drawer-header">
          <h3>{{ itemInfo ? (itemInfo.name_cn || itemInfo.name_en) : '物品信息' }}</h3>
          <button class="del" @click="closeItemDrawer">✕</button>
        </div>
        <div v-if="itemInfo" class="drawer-body">
          <!-- 基本信息 -->
          <div class="info-block">
            <h4>基本信息</h4>
            <table class="info-table">
              <tr><td>英文名</td><td>{{ itemInfo.name_en }}</td></tr>
              <tr><td>中文名</td><td>{{ itemInfo.name_cn || '-' }}</td></tr>
              <tr><td>类型</td><td>{{ itemInfo.item_type_en }}<span v-if="itemInfo.item_type_cn"> / {{ itemInfo.item_type_cn }}</span></td></tr>
              <tr><td>分类</td><td>{{ itemInfo.category || '-' }}</td></tr>
              <tr v-if="itemInfo.base_type"><td>基底</td><td>{{ itemInfo.base_type }}</td></tr>
              <tr v-if="itemInfo.variant"><td>变体</td><td>{{ itemInfo.variant }}</td></tr>
              <tr v-if="itemInfo.gem_level != null"><td>宝石等级</td><td>{{ itemInfo.gem_level }}</td></tr>
              <tr v-if="itemInfo.gem_quality != null"><td>宝石品质</td><td>{{ itemInfo.gem_quality }}</td></tr>
              <tr v-if="itemInfo.corrupted != null"><td>腐化</td><td>{{ itemInfo.corrupted ? '是' : '否' }}</td></tr>
            </table>
          </div>
          <!-- 掉率来源 -->
          <div class="info-block">
            <h4>掉率来源</h4>
            <div v-if="itemInfo.drop_sources && itemInfo.drop_sources.length">
              <div v-for="(src, idx) in itemInfo.drop_sources" :key="idx" class="drop-row">
                <span class="drop-boss">{{ src.boss_name || src.drop_source }}</span>
                <span class="drop-rate">
                  <template v-if="src.drop_source === 'boss' && src.drop_rate != null">{{ src.drop_rate * 100 }}%</template>
                  <template v-else-if="src.drop_source === 'boss'">未知</template>
                  <template v-else>{{ src.drop_source }}</template>
                </span>
              </div>
            </div>
            <div v-else class="empty-tip">暂无掉落来源记录</div>
          </div>
        </div>
        <div v-else class="drawer-body loading-tip">加载中...</div>
      </div>
    </div>
  </transition>
</template>

<style scoped>
.detail-header {
  background: linear-gradient(160deg, var(--bg-3), var(--bg-2));
  border: 1px solid var(--border); border-radius: var(--radius);
  padding: 22px 24px; margin-bottom: 20px;
}
.detail-header .back { color: var(--accent); font-size: 13px; cursor: pointer; margin-bottom: 12px; display: inline-block; }
.detail-header .back:hover { text-decoration: underline; }
.detail-header h1 { font-size: 24px; color: var(--text-bright); }
.detail-header .desc { color: var(--text-dim); font-size: 14px; margin-top: 10px; max-width: 800px; white-space: pre-wrap; }
.detail-header .actions { margin-top: 14px; display: flex; gap: 10px; align-items: center; }
.detail-grid { display: grid; grid-template-columns: 1fr 340px; gap: 20px; }
@media (max-width: 960px) { .detail-grid { grid-template-columns: 1fr; } }
.section-card { background: var(--bg-2); border: 1px solid var(--border); border-radius: var(--radius); padding: 20px; margin-bottom: 20px; }
.section-card.cost { border-left: 3px solid var(--red); }
.section-card.income { border-left: 3px solid var(--green); }
.section-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px; }
.section-title { font-size: 16px; color: var(--text-bright); display: flex; align-items: center; gap: 8px; }
.section-title .ico { width: 28px; height: 28px; border-radius: 6px; display: inline-flex; align-items: center; justify-content: center; font-size: 13px; font-weight: 700; }
.section-card.cost .ico { background: rgba(229, 106, 106, .15); color: var(--red); }
.section-card.income .ico { background: rgba(103, 194, 138, .15); color: var(--green); }
.section-total { font-size: 14px; color: var(--text-dim); }
.section-total b { font-size: 18px; font-weight: 700; margin-left: 6px; color: var(--text-bright); }
.item-table { width: 100%; border-collapse: collapse; font-size: 14px; }
.item-table th { text-align: left; color: var(--text-dim); font-weight: 500; padding: 10px 12px; border-bottom: 1px solid var(--border); font-size: 12px; }
.item-table td { padding: 10px 12px; border-bottom: 1px solid rgba(42, 46, 58, .5); vertical-align: middle; }
.item-name { display: flex; align-items: center; gap: 10px; }
.item-ico { width: 30px; height: 30px; border-radius: 6px; background: var(--bg-3); border: 1px solid var(--border); flex-shrink: 0; display: flex; align-items: center; justify-content: center; font-size: 14px; }
.price-cell { font-weight: 600; font-size: 15px; color: var(--text-bright); }
.price-none { color: var(--red); font-size: 12px; }
.summary-card { position: sticky; top: 80px; }
.summary-item { display: flex; justify-content: space-between; padding: 10px 0; border-bottom: 1px solid var(--border); font-size: 14px; }
.summary-item .lbl { color: var(--text-dim); }
.summary-item .val { font-weight: 600; color: var(--text-bright); }
.summary-total { display: flex; justify-content: space-between; padding: 14px 0; font-size: 16px; }
.summary-total .lbl { color: var(--text-dim); }
.summary-total .val { font-weight: 800; font-size: 22px; }
.val.green { color: var(--green); }
.val.red { color: var(--red); }
.trend-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px; }
.day-switch { display: flex; border: 1px solid var(--border); border-radius: 8px; overflow: hidden; }
.day-switch button { background: var(--bg-2); color: var(--text-dim); border: none; padding: 5px 14px; font-size: 12px; cursor: pointer; transition: all .2s; }
.day-switch button.active { background: linear-gradient(135deg, rgba(200,161,92,.2), rgba(200,161,92,.08)); color: var(--accent); font-weight: 600; }
.trend-legend { display: flex; gap: 16px; margin-bottom: 10px; flex-wrap: wrap; }
.legend-dot { width: 10px; height: 10px; border-radius: 3px; display: inline-block; }
.legend-item { cursor: pointer; transition: opacity .2s; }
.legend-item:hover { opacity: .8; }
.legend-item.dim { opacity: .3; text-decoration: line-through; }
.sync-col { font-size: 11px; white-space: nowrap; }
.sync-val { color: var(--text-dim); }
.sync-none { color: var(--text-dim); opacity: .6; }

/* 物品行可点击 */
.item-row-click { cursor: pointer; transition: background .15s; }
.item-row-click:hover { background: var(--bg-3); }
.item-link { color: var(--text-bright); font-weight: 600; }
.item-row-click:hover .item-link { color: var(--accent); }

/* 物品信息抽屉 */
.drawer-overlay {
  position: fixed; inset: 0; background: rgba(0,0,0,.5); z-index: 200;
  display: flex; justify-content: flex-end;
}
.drawer {
  width: 400px; max-width: 92vw; height: 100%;
  background: var(--bg-2); border-left: 1px solid var(--border);
  display: flex; flex-direction: column;
  box-shadow: -8px 0 24px rgba(0,0,0,.4);
}
.drawer-header {
  display: flex; justify-content: space-between; align-items: center;
  padding: 16px 18px; border-bottom: 1px solid var(--border);
}
.drawer-header h3 { font-size: 15px; color: var(--text-bright); }
.del { background: none; border: none; color: var(--text-dim); cursor: pointer; font-size: 16px; }
.del:hover { color: var(--red); }
.drawer-body { flex: 1; overflow-y: auto; padding: 16px 18px; }
.info-block { margin-bottom: 20px; }
.info-block h4 {
  font-size: 13px; color: var(--accent); margin-bottom: 10px;
  padding-bottom: 8px; border-bottom: 1px solid var(--border);
}
.info-table { width: 100%; border-collapse: collapse; font-size: 13px; }
.info-table td { padding: 6px 0; border-bottom: 1px solid rgba(42,46,58,.4); }
.info-table td:first-child { color: var(--text-dim); width: 90px; }
.info-table td:last-child { color: var(--text-bright); }
.drop-row {
  display: flex; justify-content: space-between; align-items: center;
  padding: 8px 0; border-bottom: 1px solid rgba(42,46,58,.4);
}
.drop-boss { color: var(--text-bright); font-size: 13px; }
.drop-rate { color: var(--green); font-size: 13px; font-weight: 600; }
.empty-tip { color: var(--text-dim); font-size: 12px; padding: 8px 0; }

.slide-enter-active, .slide-leave-active { transition: opacity .25s; }
.slide-enter-active .drawer, .slide-leave-active .drawer { transition: transform .25s; }
.slide-enter-from, .slide-leave-to { opacity: 0; }
.slide-enter-from .drawer, .slide-leave-to .drawer { transform: translateX(100%); }
</style>
