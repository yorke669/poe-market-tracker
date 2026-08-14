<script setup>
import { ref, computed, onMounted, inject, watch } from 'vue'
import {
  getItems, getItemTypeOptions, getItemTypeGroups, createItem, updateItem, deleteItem,
  getBosses, createBoss, updateBoss, deleteBoss,
  getItemDrops, createItemDrop, updateItemDrop, deleteItemDrop,
  checkPrices, getItem, getItemTypeStats,
} from '../api'
import { useCurrency } from '../composables/useCurrency'

const { showToast, server, currency } = useCurrency()

// 左侧菜单
const activeMenu = ref('item') // 'item' | 'boss'

// ---------- 物品管理 ----------
const items = ref([])
const itemLoading = ref(false)
const itemSearchCn = ref('')   // 中文模糊
const itemSearchEn = ref('')   // 英文模糊
const itemTypeFilter = ref('') // 物品类型下拉
const itemStatusFilter = ref('') // 检测状态：'' / pass / fail / none
const itemChecking = ref('') // 正在检测的 item_uuid（en/cn 分开处理）

// 分页状态
const currentPage = ref(1)
const pageSize = ref(20)
const totalItems = ref(0)

// 类型统计（所有数据）
const typeStats = ref([])

// Boss 数据（用于掉率来源映射）
const bosses = ref([])

// 批量勾选
const selectedItems = ref([]) // 勾选的 item_uuid
const batchChecking = ref('') // 批量检测中：'en' / 'cn' / ''

const allChecked = computed(() =>
  filteredItems.value.length > 0 && filteredItems.value.every((i) => selectedItems.value.includes(i.item_uuid))
)

function toggleAll() {
  if (allChecked.value) {
    selectedItems.value = selectedItems.value.filter((u) => !filteredItems.value.some((i) => i.item_uuid === u))
  } else {
    filteredItems.value.forEach((i) => {
      if (!selectedItems.value.includes(i.item_uuid)) selectedItems.value.push(i.item_uuid)
    })
  }
}

function toggleItem(uuid) {
  const idx = selectedItems.value.indexOf(uuid)
  if (idx >= 0) selectedItems.value.splice(idx, 1)
  else selectedItems.value.push(uuid)
}

function isSelected(uuid) { return selectedItems.value.includes(uuid) }

// 物品类型下拉选项（按 item_type_cn 去重）
const itemTypeOptions = computed(() => {
  const set = new Set()
  items.value.forEach((i) => { if (i.item_type_cn) set.add(i.item_type_cn) })
  return [...set].sort()
})

// 类型侧栏分组（Ninja 风格：GENERAL / EQUIPMENT & GEMS / ATLAS / CRAFTING）
const typeGroups = ref([]) // [{group, types:[{item_type_en,item_type_cn,category,icon}]}]
const itemTypeFilterEn = ref('') // 按 item_type_en 精确筛选（侧栏选中）

async function loadTypeGroups() {
  try { typeGroups.value = await getItemTypeGroups() } catch (e) { showToast('加载类型分组失败: ' + e.message, true) }
}

// 切换类型筛选：再次点击同一项取消（不过滤，显示全部）
function toggleTypeFilter(en) {
  itemTypeFilterEn.value = (itemTypeFilterEn.value === en ? '' : en)
}

// 各类型物品数量（用于侧栏徽标展示）
const itemCountByType = computed(() => {
  const map = {}
  typeStats.value.forEach((s) => {
    map[s.item_type_en] = s.count
  })
  return map
})

// 匹配检测状态（en 或 cn 任一满足）
function matchStatus(i, status) {
  if (!status) return true
  if (status === 'pass') return i.check_status_en === 'pass' || i.check_status_cn === 'pass'
  if (status === 'fail') return i.check_status_en === 'fail' || i.check_status_cn === 'fail'
  if (status === 'none') return (i.check_status_en || i.check_status_cn || 'none') === 'none'
  return true
}

const filteredItems = computed(() => items.value)

async function loadItems() {
  itemLoading.value = true
  try {
    const data = await getItems({
      page: currentPage.value,
      pageSize: pageSize.value,
      nameCn: itemSearchCn.value || undefined,
      nameEn: itemSearchEn.value || undefined,
      itemTypeEn: itemTypeFilterEn.value || undefined,
      checkStatus: itemStatusFilter.value || undefined,
    })
    items.value = data.items || []
    totalItems.value = data.total || 0
  } catch (e) { showToast('加载物品失败: ' + e.message, true) }
  itemLoading.value = false
}

async function loadTypeStats() {
  try {
    typeStats.value = await getItemTypeStats()
  } catch (e) {
    console.error('加载类型统计失败:', e)
  }
}

function getItemPrice(it) {
  const currentServer = server.value
  const currentCurrency = currency.value
  const price = currentServer === 'en'
    ? (currentCurrency === 'divine' ? it.price_divine_en : it.price_chaos_en)
    : (currentCurrency === 'divine' ? it.price_divine_cn : it.price_chaos_cn)
  return price ? (currentCurrency === 'divine' ? price.toFixed(2) + ' D' : price.toFixed(1) + ' C') : null
}

function getItemSyncTime(it) {
  const currentServer = server.value
  const syncTime = currentServer === 'en' ? it.last_sync_time_en : it.last_sync_time_cn
  return syncTime ? formatSyncTime(syncTime) : null
}

function formatSyncTime(timeStr) {
  if (!timeStr) return null
  const date = new Date(timeStr)
  const now = new Date()
  const diff = now - date
  const minutes = Math.floor(diff / 60000)
  const hours = Math.floor(diff / 3600000)
  const days = Math.floor(diff / 86400000)
  if (days > 0) return days + '天前'
  if (hours > 0) return hours + '小时前'
  if (minutes > 0) return minutes + '分钟前'
  return '刚刚'
}

// 检测（国际服 / 国服）：用物品中英文名 + 类型去实时查询，检测状态由后端记录
async function checkItem(it, server) {
  const tag = server === 'en' ? 'en' : 'cn'
  itemChecking.value = it.item_uuid + ':' + tag
  try {
    await checkPrices([
      {
        item_uuid: it.item_uuid,
        item_name_en: it.name_en,
        item_name_cn: it.name_cn,
        item_type_en: it.item_type_en,
      },
    ], server)
    await loadItems() // 刷新检测状态
  } catch (e) {
    showToast(`检测失败: ${it.name_en} - ${e.message}`, true)
  }
  itemChecking.value = ''
}

// 批量检测：前端循环，逐个调用检测接口
async function batchCheck(server) {
  const tag = server === 'en' ? 'en' : 'cn'
  if (selectedItems.value.length === 0) { showToast('请先勾选物品', true); return }
  batchChecking.value = tag
  let ok = 0, fail = 0
  try {
    for (const uuid of selectedItems.value) {
      const it = items.value.find((i) => i.item_uuid === uuid)
      if (!it) continue
      try {
        await checkPrices([
          { item_uuid: it.item_uuid, item_name_en: it.name_en, item_name_cn: it.name_cn, item_type_en: it.item_type_en },
        ], server)
        ok++
      } catch (e) {
        fail++
      }
    }
    showToast(`批量检测${server === 'en' ? '国际服' : '国服'}完成：成功 ${ok} / 失败 ${fail}`)
    await loadItems() // 刷新检测状态
    selectedItems.value = [] // 检测完清除勾选
  } finally {
    batchChecking.value = ''
  }
}

// 物品新增/编辑
const showItemForm = ref(false)
const editingItem = ref(null)
const itemForm = ref({ name_en: '', name_cn: '', item_type_en: '', item_type_cn: '', category: '' })
const itemSaving = ref(false)

// 内置类型选项（PoE 1 全类型，选中自动带出中英文 + category）
const typeOptions = ref([])
async function loadTypeOptions() {
  try { typeOptions.value = await getItemTypeOptions() } catch (e) { showToast('加载类型选项失败: ' + e.message, true) }
}

// 编辑时若当前 item_type_en 不在内置列表，补充进去，保证下拉能回显
const mergedTypeOptions = computed(() => {
  const opts = [...typeOptions.value]
  const cur = itemForm.value.item_type_en
  if (cur && !opts.some((t) => t.item_type_en === cur)) {
    opts.unshift({ item_type_en: cur, item_type_cn: itemForm.value.item_type_cn, category: itemForm.value.category, label: cur + (itemForm.value.item_type_cn ? ' / ' + itemForm.value.item_type_cn : '') })
  }
  return opts
})

function onTypeSelect() {
  const t = typeOptions.value.find((o) => o.item_type_en === itemForm.value.item_type_en)
  if (t) {
    itemForm.value.item_type_cn = t.item_type_cn
    itemForm.value.category = t.category
  }
}

function openItemCreate() {
  editingItem.value = null
  itemForm.value = { name_en: '', name_cn: '', item_type_en: '', item_type_cn: '', category: '' }
  showItemForm.value = true
}

function openItemEdit(it) {
  editingItem.value = it
  itemForm.value = {
    name_en: it.name_en, name_cn: it.name_cn || '', item_type_en: it.item_type_en || '',
    item_type_cn: it.item_type_cn || '', category: it.category || '',
  }
  showItemForm.value = true
}

async function saveItem() {
  if (!itemForm.value.name_en.trim()) { showToast('英文名必填', true); return }
  itemSaving.value = true
  try {
    if (editingItem.value) {
      await updateItem(editingItem.value.item_uuid, itemForm.value)
      showToast('物品已更新')
    } else {
      await createItem(itemForm.value)
      showToast('物品已新增')
    }
    showItemForm.value = false
    await loadItems()
  } catch (e) { showToast('保存失败: ' + e.message, true) }
  itemSaving.value = false
}

async function removeItem(it) {
  if (!window.confirm(`确定删除物品「${it.name_en}」吗？`)) return
  try {
    await deleteItem(it.item_uuid)
    showToast('物品已删除')
    await loadItems()
  } catch (e) { showToast('删除失败: ' + e.message, true) }
}

function checkStatus(it, server) {
  return server === 'en' ? it.check_status_en : it.check_status_cn
}

// ---------- 物品详情弹窗 ----------
const showItemDetail = ref(false)
const detailItem = ref(null)
const detailDrops = ref([])
const detailLoading = ref(false)

async function openItemDetail(it) {
  detailItem.value = it
  detailDrops.value = []
  showItemDetail.value = true
  detailLoading.value = true
  try {
    // 获取掉率来源
    const drops = await getItemDrops({ itemUuid: it.item_uuid })
    // 映射 boss_uuid 到 boss 名称
    const bossMap = new Map(bosses.value.map(b => [b.boss_uuid, b.name]))
    detailDrops.value = (drops || []).map(d => {
      // 根据 drop_source 确定来源名称
      let sourceName = '-'
      if (d.drop_source === 'boss' && d.boss_uuid) {
        sourceName = bossMap.get(d.boss_uuid) || d.boss_uuid
      } else if (d.drop_source === 'world') {
        sourceName = '世界掉落'
      } else if (d.drop_source === 'map') {
        sourceName = '地图掉落'
      } else if (d.drop_source === 'craft') {
        sourceName = '制作获得'
      }
      return {
        ...d,
        source_name: sourceName,
      }
    })
  } catch (e) {
    showToast('加载掉率失败: ' + e.message, true)
  }
  detailLoading.value = false
}

// ---------- Boss 管理 ----------
const bossLoading = ref(false)
const bossSearch = ref('')
const filteredBosses = computed(() => {
  const k = bossSearch.value.trim().toLowerCase()
  if (!k) return bosses.value
  return bosses.value.filter((b) =>
    (b.name || '').toLowerCase().includes(k) || (b.name_en || '').toLowerCase().includes(k)
  )
})

async function loadBosses() {
  bossLoading.value = true
  try { bosses.value = await getBosses() } catch (e) { showToast('加载 Boss 失败: ' + e.message, true) }
  bossLoading.value = false
}

// Boss 新增/编辑
const showBossForm = ref(false)
const editingBoss = ref(null)
const bossForm = ref({ name: '', name_en: '', zone: '', description: '' })
const bossSaving = ref(false)

function openBossCreate() {
  editingBoss.value = null
  bossForm.value = { name: '', name_en: '', zone: '', description: '' }
  showBossForm.value = true
}

function openBossEdit(b) {
  editingBoss.value = b
  bossForm.value = { name: b.name, name_en: b.name_en || '', zone: b.zone || '', description: b.description || '' }
  showBossForm.value = true
}

async function saveBoss() {
  if (!bossForm.value.name.trim()) { showToast('Boss 名称必填', true); return }
  bossSaving.value = true
  try {
    if (editingBoss.value) {
      await updateBoss(editingBoss.value.boss_uuid, bossForm.value)
      showToast('Boss 已更新')
    } else {
      await createBoss(bossForm.value)
      showToast('Boss 已新增')
    }
    showBossForm.value = false
    await loadBosses()
  } catch (e) { showToast('保存失败: ' + e.message, true) }
  bossSaving.value = false
}

async function removeBoss(b) {
  if (!window.confirm(`确定删除 Boss「${b.name}」吗？相关掉落关联也会被清除。`)) return
  try {
    await deleteBoss(b.boss_uuid)
    showToast('Boss 已删除')
    await loadBosses()
  } catch (e) { showToast('删除失败: ' + e.message, true) }
}

// ---------- Boss 掉落配置 ----------
const showDropPanel = ref(false)
const curBoss = ref(null)
const drops = ref([])
const dropItemMap = ref({}) // item_uuid -> item
const dropLoading = ref(false)
const dropForm = ref({ item_uuids: [] })
const dropSaving = ref(false)

// 弹窗内可选物品：item 类物品（不关注掉率，只配置掉落关系）
const dropSelectableItems = computed(() => items.value.filter((i) => i.category === 'item'))

async function openDropPanel(b) {
  curBoss.value = b
  showDropPanel.value = true
  dropForm.value = { item_uuids: [] }
  await loadItems() // 用于选择物品
  dropItemMap.value = {}
  items.value.forEach((i) => { dropItemMap.value[i.item_uuid] = i })
  await loadDrops()
}

async function loadDrops() {
  if (!curBoss.value) return
  dropLoading.value = true
  try {
    drops.value = await getItemDrops({ bossUuid: curBoss.value.boss_uuid })
  } catch (e) { showToast('加载掉落失败: ' + e.message, true) }
  dropLoading.value = false
}

function dropItemName(drop) {
  const it = dropItemMap.value[drop.item_uuid]
  return it ? (it.name_cn || it.name_en) : (drop.item_uuid || '').slice(0, 8)
}

async function addDrop() {
  const uuids = dropForm.value.item_uuids
  if (!uuids || uuids.length === 0) { showToast('请选择物品', true); return }
  dropSaving.value = true
  let added = 0
  try {
    // 逐个选中物品创建掉落记录（掉率直接落 item 自身值，前端不关注）
    for (const uuid of uuids) {
      const it = dropItemMap.value[uuid]
      await createItemDrop({
        item_uuid: uuid,
        drop_source: 'boss',
        boss_uuid: curBoss.value.boss_uuid,
        drop_rate: it && it.drop_rate != null ? it.drop_rate : null,
      })
      added++
    }
    showToast(`已添加 ${added} 个掉落关联`)
    dropForm.value = { item_uuids: [] }
    await loadDrops()
  } catch (e) { showToast('添加失败: ' + e.message, true) }
  dropSaving.value = false
}

async function removeDrop(drop) {
  try {
    await deleteItemDrop(drop.id)
    showToast('掉落关联已删除')
    await loadDrops()
  } catch (e) { showToast('删除失败: ' + e.message, true) }
}

function switchMenu(m) {
  activeMenu.value = m
}

function goToPage(page) {
  currentPage.value = page
  loadItems()
}

// 筛选变化时重新加载
watch([itemSearchCn, itemSearchEn, itemTypeFilterEn, itemStatusFilter], () => {
  currentPage.value = 1
  loadItems()
})

onMounted(() => { loadItems(); loadBosses(); loadTypeOptions(); loadTypeGroups(); loadTypeStats() })

</script>

<template>
  <div class="container admin-layout">
    <!-- 顶部菜单（物品/Boss 切换） -->
    <div class="admin-tabs">
      <button class="admin-tab" :class="{ active: activeMenu === 'item' }" @click="switchMenu('item')">
        物品管理
      </button>
      <button class="admin-tab" :class="{ active: activeMenu === 'boss' }" @click="switchMenu('boss')">
        Boss 管理
      </button>
    </div>

    <!-- 右侧内容 -->
    <main class="admin-main">
      <!-- ============ 物品管理 ============ -->
      <template v-if="activeMenu === 'item'">
        <div class="admin-main-inner">
        <!-- Ninja 风格左侧类型分类 -->
        <aside class="ninja-side">
          <div
            class="ninja-side-item"
            :class="{ active: itemTypeFilterEn === '' }"
            @click="itemTypeFilterEn = ''"
          >
            <span class="ninja-side-icon">📋</span>
            <span class="ninja-side-label">全部物品</span>
            <span class="ninja-side-count">{{ totalItems }}</span>
          </div>
          <template v-for="g in typeGroups" :key="g.group">
            <div class="ninja-side-group">{{ g.group }}</div>
            <div
              v-for="t in g.types"
              :key="t.item_type_en"
              class="ninja-side-item"
              :class="{ active: itemTypeFilterEn === t.item_type_en }"
              :title="t.item_type_cn + '（' + t.item_type_en + '）'"
              @click="toggleTypeFilter(t.item_type_en)"
            >
              <span class="ninja-side-icon">{{ t.icon }}</span>
              <span class="ninja-side-label">{{ t.item_type_cn }}</span>
              <span class="ninja-side-count">{{ itemCountByType[t.item_type_en] || 0 }}</span>
            </div>
          </template>
        </aside>
        <div class="admin-content">
        <div class="admin-head">
          <h2>物品管理 <span class="head-hint">{{ itemTypeFilterEn ? '· 已筛选: ' + (typeGroups.flatMap(g => g.types).find(x => x.item_type_en === itemTypeFilterEn)?.item_type_cn || itemTypeFilterEn) : '' }}</span></h2>
          <div class="head-actions">
            <button class="btn" @click="openItemCreate">＋ 新增物品</button>
          </div>
        </div>
        <div class="filter-bar">
          <input v-model="itemSearchCn" class="input" placeholder="中文模糊..." style="width:150px" />
          <input v-model="itemSearchEn" class="input" placeholder="英文模糊..." style="width:180px" />
          <select v-model="itemTypeFilter" class="input" style="width:150px">
            <option value="">全部类型</option>
            <option v-for="t in itemTypeOptions" :key="t" :value="t">{{ t }}</option>
          </select>
          <select v-model="itemStatusFilter" class="input" style="width:130px">
            <option value="">全部状态</option>
            <option value="pass">通过</option>
            <option value="fail">失败</option>
            <option value="none">未检测</option>
          </select>
          <template v-if="selectedItems.length">
            <span class="sel-count">已选 {{ selectedItems.length }}</span>
            <button class="btn ghost" :disabled="!!batchChecking" @click="batchCheck('en')">
              {{ batchChecking === 'en' ? '批量检测中...' : '批量检en' }}
            </button>
            <button class="btn ghost" :disabled="!!batchChecking" @click="batchCheck('cn')">
              {{ batchChecking === 'cn' ? '批量检测中...' : '批量检cn' }}
            </button>
          </template>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th class="col-check"><input type="checkbox" :checked="allChecked" @change="toggleAll" /></th>
                <th>中文名</th><th>英文名</th><th>类型</th><th>价格</th><th>同步时间</th><th>检测(国际服)</th><th>检测(国服)</th><th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-if="itemLoading"><td class="empty-cell" colspan="9">加载中...</td></tr>
              <tr v-else-if="filteredItems.length === 0"><td class="empty-cell" colspan="9">暂无物品</td></tr>
              <tr v-for="it in filteredItems" :key="it.item_uuid" :class="isSelected(it.item_uuid) ? 'row-selected' : ''">
                <td class="col-check"><input type="checkbox" :checked="isSelected(it.item_uuid)" @change="toggleItem(it.item_uuid)" /></td>
                <td><span class="item-name-link" @click="openItemDetail(it)">{{ it.name_cn || '-' }}</span></td>
                <td><span class="item-name-link en-name" @click="openItemDetail(it)">{{ it.name_en }}</span></td>
                <td>{{ it.item_type_cn || it.item_type_en || '-' }}</td>
                <td>
                  <span v-if="getItemPrice(it)" class="price-value">{{ getItemPrice(it) }}</span>
                  <span v-else class="price-empty">-</span>
                </td>
                <td>
                  <span v-if="getItemSyncTime(it)" class="sync-time">{{ getItemSyncTime(it) }}</span>
                  <span v-else class="sync-empty">-</span>
                </td>
                <td>
                  <span class="check-tag" :class="checkStatus(it, 'en')">{{ checkStatus(it, 'en') || '未检' }}</span>
                </td>
                <td>
                  <span class="check-tag" :class="checkStatus(it, 'cn')">{{ checkStatus(it, 'cn') || '未检' }}</span>
                </td>
                <td>
                  <div class="row-actions">
                    <button class="link-btn" :disabled="itemChecking === it.item_uuid + ':en'" @click="checkItem(it, 'en')">
                      {{ itemChecking === it.item_uuid + ':en' ? '检测中...' : '检en' }}
                    </button>
                    <button class="link-btn" :disabled="itemChecking === it.item_uuid + ':cn'" @click="checkItem(it, 'cn')">
                      {{ itemChecking === it.item_uuid + ':cn' ? '检测中...' : '检cn' }}
                    </button>
                    <button class="link-btn" @click="openItemEdit(it)">修改</button>
                    <button class="link-btn danger" @click="removeItem(it)">删除</button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
          <!-- 分页 -->
          <div class="pagination">
            <button class="btn ghost" :disabled="currentPage <= 1" @click="goToPage(currentPage - 1)">上一页</button>
            <span class="page-info">第 {{ currentPage }} 页 / 共 {{ Math.ceil(totalItems / pageSize) }} 页 ({{ totalItems }} 条)</span>
            <button class="btn ghost" :disabled="currentPage >= Math.ceil(totalItems / pageSize)" @click="goToPage(currentPage + 1)">下一页</button>
          </div>
        </div>
        </div>
        </div>
      </template>

      <!-- ============ Boss 管理 ============ -->
      <template v-else>
        <div class="admin-head">
          <h2>Boss 管理</h2>
          <div class="head-actions">
            <input v-model="bossSearch" class="input" placeholder="搜索 Boss..." style="width:220px" />
            <button class="btn" @click="openBossCreate">＋ 新增 Boss</button>
          </div>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr><th>Boss 名称</th><th>英文名</th><th>区域</th><th>操作</th></tr>
            </thead>
            <tbody>
              <tr v-if="bossLoading"><td class="empty-cell" colspan="4">加载中...</td></tr>
              <tr v-else-if="filteredBosses.length === 0"><td class="empty-cell" colspan="4">暂无 Boss</td></tr>
              <tr v-for="b in filteredBosses" :key="b.boss_uuid">
                <td class="boss-name">{{ b.name }}</td>
                <td>{{ b.name_en || '-' }}</td>
                <td>{{ b.zone || '-' }}</td>
                <td>
                  <div class="row-actions">
                    <button class="link-btn" @click="openDropPanel(b)">配置掉落</button>
                    <button class="link-btn" @click="openBossEdit(b)">修改</button>
                    <button class="link-btn danger" @click="removeBoss(b)">删除</button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </template>
    </main>

    <!-- 物品详情 Modal -->
    <div v-if="showItemDetail" class="modal-overlay" @click.self="showItemDetail = false">
      <div class="modal-box">
        <div class="modal-header">
          <h3>物品详情 - {{ detailItem?.name_cn || detailItem?.name_en }}</h3>
          <button class="close" @click="showItemDetail = false">✕</button>
        </div>
        <div class="modal-body">
          <!-- 基本信息 -->
          <div class="detail-section">
            <h4 class="detail-title">基本信息</h4>
            <div class="detail-grid">
              <div class="detail-field">
                <label>英文名</label>
                <span class="detail-value">{{ detailItem?.name_en || '-' }}</span>
              </div>
              <div class="detail-field">
                <label>中文名</label>
                <span class="detail-value">{{ detailItem?.name_cn || '-' }}</span>
              </div>
              <div class="detail-field">
                <label>类型</label>
                <span class="detail-value">{{ detailItem?.item_type_cn || detailItem?.item_type_en || '-' }}</span>
              </div>
              <div class="detail-field">
                <label>分类</label>
                <span class="detail-value">{{ detailItem?.category || '-' }}</span>
              </div>
              <div class="detail-field">
                <label>检测状态(国际服)</label>
                <span class="check-tag" :class="detailItem?.check_status_en">{{ detailItem?.check_status_en || '未检' }}</span>
              </div>
              <div class="detail-field">
                <label>检测状态(国服)</label>
                <span class="check-tag" :class="detailItem?.check_status_cn">{{ detailItem?.check_status_cn || '未检' }}</span>
              </div>
            </div>
          </div>

          <!-- 掉率来源 -->
          <div class="detail-section">
            <h4 class="detail-title">掉率来源 ({{ detailDrops.length }})</h4>
            <div v-if="detailLoading" class="empty-cell">加载中...</div>
            <div v-else-if="detailDrops.length === 0" class="empty-cell">暂无掉率数据</div>
            <table v-else class="drop-table">
              <thead>
                <tr>
                  <th>来源</th>
                  <th>掉率</th>
                  <th>备注</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="drop in detailDrops" :key="drop.id">
                  <td>{{ drop.source_name }}</td>
                  <td>{{ drop.drop_rate ? (drop.drop_rate * 100).toFixed(2) + '%' : '-' }}</td>
                  <td>{{ drop.note || '-' }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn ghost" @click="showItemDetail = false">关闭</button>
        </div>
      </div>
    </div>

    <!-- 物品新增/编辑 Modal -->
    <div v-if="showItemForm" class="modal-overlay" @click.self="showItemForm = false">
      <div class="modal-box small">
        <div class="modal-header">
          <h3>{{ editingItem ? '编辑物品' : '新增物品' }}</h3>
          <button class="close" @click="showItemForm = false">✕</button>
        </div>
        <div class="modal-body">
          <div class="field"><label>英文名 *</label><input v-model="itemForm.name_en" class="input" placeholder="poe.ninja 精确匹配名" /></div>
          <div class="field"><label>中文名</label><input v-model="itemForm.name_cn" class="input" placeholder="中文展示名" /></div>
          <div class="field"><label>分类 *</label>
            <select v-model="itemForm.item_type_en" class="input" @change="onTypeSelect">
              <option value="">请选择类型</option>
              <option v-for="t in mergedTypeOptions" :key="t.item_type_en" :value="t.item_type_en">{{ t.label }}</option>
            </select>
          </div>
          <div class="field-row">
            <div class="field"><label>类型(英)</label><input v-model="itemForm.item_type_en" class="input" placeholder="SkillGem/Fragment" /></div>
            <div class="field"><label>类型(中)</label><input v-model="itemForm.item_type_cn" class="input" placeholder="技能宝石/碎片" /></div>
          </div>
          <div class="field"><label>分类值</label>
            <select v-model="itemForm.category" class="input">
              <option value="">自动推导</option><option value="currency">currency</option><option value="item">item</option>
            </select>
          </div>
        </div>
        <div class="modal-footer">
          <button class="btn ghost" @click="showItemForm = false">取消</button>
          <button class="btn" :disabled="itemSaving" @click="saveItem">{{ itemSaving ? '保存中...' : '保存' }}</button>
        </div>
      </div>
    </div>

    <!-- Boss 新增/编辑 Modal -->
    <div v-if="showBossForm" class="modal-overlay" @click.self="showBossForm = false">
      <div class="modal-box small">
        <div class="modal-header">
          <h3>{{ editingBoss ? '编辑 Boss' : '新增 Boss' }}</h3>
          <button class="close" @click="showBossForm = false">✕</button>
        </div>
        <div class="modal-body">
          <div class="field"><label>Boss 名称 *</label><input v-model="bossForm.name" class="input" placeholder="含难度，如 贤主 84" /></div>
          <div class="field"><label>英文名</label><input v-model="bossForm.name_en" class="input" /></div>
          <div class="field"><label>区域</label><input v-model="bossForm.zone" class="input" /></div>
          <div class="field"><label>描述</label><textarea v-model="bossForm.description" class="input" rows="3"></textarea></div>
        </div>
        <div class="modal-footer">
          <button class="btn ghost" @click="showBossForm = false">取消</button>
          <button class="btn" :disabled="bossSaving" @click="saveBoss">{{ bossSaving ? '保存中...' : '保存' }}</button>
        </div>
      </div>
    </div>

    <!-- Boss 掉落配置 Modal -->
    <div v-if="showDropPanel" class="modal-overlay" @click.self="showDropPanel = false">
      <div class="modal-box">
        <div class="modal-header">
          <h3>「{{ curBoss && curBoss.name }}」掉落配置</h3>
          <button class="close" @click="showDropPanel = false">✕</button>
        </div>
        <div class="modal-body">
          <div class="drop-add">
            <el-select
              v-model="dropForm.item_uuids"
              multiple
              filterable
              placeholder="搜索并多选物品"
              collapse-tags
              collapse-tags-tooltip
              :max-collapse-tags="2"
            >
              <el-option
                v-for="i in dropSelectableItems"
                :key="i.item_uuid"
                :value="i.item_uuid"
                :label="(i.name_cn || i.name_en) + '（' + i.name_en + '）'"
              />
            </el-select>
            <button class="btn" :disabled="dropSaving" @click="addDrop">＋ 添加选中</button>
          </div>
          <table class="item-table">
            <thead><tr><th>物品</th><th>操作</th></tr></thead>
            <tbody>
              <tr v-if="dropLoading"><td class="empty-cell" colspan="2">加载中...</td></tr>
              <tr v-else-if="drops.length === 0"><td class="empty-cell" colspan="2">暂无掉落关联</td></tr>
              <tr v-for="d in drops" :key="d.id">
                <td>{{ dropItemName(d) }}</td>
                <td><button class="link-btn danger" @click="removeDrop(d)">删除</button></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.admin-layout { display: flex; flex-direction: column; gap: 16px; }

/* 顶部 tab（物品 / Boss 切换） */
.admin-tabs {
  display: flex; gap: 4px; align-self: flex-start;
  background: var(--bg-2); border: 1px solid var(--border); border-radius: 10px; padding: 4px;
}
.admin-tab {
  background: none; border: none; color: var(--text-dim); font-size: 13px;
  padding: 8px 18px; border-radius: 8px; cursor: pointer; transition: all .15s;
}
.admin-tab:hover { color: var(--text-bright); background: var(--bg-3); }
.admin-tab.active {
  background: linear-gradient(135deg, rgba(200,161,92,.2), rgba(200,161,92,.08));
  color: var(--accent); font-weight: 600;
}

.admin-main { flex: 1; min-width: 0; }
.admin-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.head-hint { font-size: 13px; font-weight: 400; color: var(--accent); margin-left: 8px; }

/* ---------- 物品管理：Ninja 风格类型侧栏 ---------- */
.admin-main-inner { display: flex; gap: 18px; align-items: flex-start; min-width: 0; }
.admin-content { flex: 1; min-width: 0; display: flex; flex-direction: column; }
.ninja-side {
  width: 230px; flex-shrink: 0;
  background: var(--bg-2); border: 1px solid var(--border);
  border-radius: 12px; padding: 10px 6px;
  display: flex; flex-direction: column; gap: 2px;
  position: sticky; top: 90px;
  max-height: calc(100vh - 110px); overflow-y: auto;
  align-self: flex-start;
}
.ninja-side::-webkit-scrollbar {
  width: 6px;
}
.ninja-side::-webkit-scrollbar-track {
  background: transparent;
}
.ninja-side::-webkit-scrollbar-thumb {
  background: var(--border);
  border-radius: 3px;
}
.ninja-side::-webkit-scrollbar-thumb:hover {
  background: var(--text-2);
}
.ninja-side-group {
  font-size: 11px; font-weight: 700; color: var(--text-dim);
  letter-spacing: 1px; padding: 14px 12px 4px;
}
.ninja-side-item {
  display: flex; align-items: center; gap: 10px;
  padding: 8px 12px; border-radius: 8px;
  font-size: 13px; color: var(--text); cursor: pointer;
  transition: all .15s; user-select: none;
}
.ninja-side-item:hover { background: var(--bg-3); color: var(--text-bright); }
.ninja-side-item.active {
  background: var(--bg-3); color: var(--text-bright); font-weight: 600;
  box-shadow: inset 3px 0 0 var(--accent);
}
.ninja-side-icon {
  width: 22px; flex-shrink: 0; font-size: 16px; text-align: center;
  filter: drop-shadow(0 1px 1px rgba(0,0,0,.4));
}
.ninja-side-label {
  flex: 1; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.ninja-side-count {
  font-size: 11px; color: var(--text-dim);
  background: var(--bg); padding: 1px 7px; border-radius: 8px;
  min-width: 22px; text-align: center;
}
.ninja-side-item.active .ninja-side-count {
  color: var(--accent); background: rgba(200,161,92,.12);
}
.admin-head h2 { font-size: 18px; color: var(--text-bright); }
.head-actions { display: flex; gap: 10px; align-items: center; }
.table-wrap { overflow-x: auto; }
table { width: 100%; border-collapse: collapse; }
th { text-align: left; padding: 10px 12px; color: var(--text-dim); font-size: 12px; font-weight: 600; border-bottom: 1px solid var(--border); }
td { padding: 10px 12px; border-bottom: 1px solid rgba(42,46,58,.5); font-size: 13px; color: var(--text); }
.empty-cell { text-align: center; color: var(--text-dim); padding: 24px; }
.en-name { font-family: ui-monospace, monospace; font-size: 12px; }
.item-name-link { color: var(--accent); cursor: pointer; transition: opacity .2s; }
.item-name-link:hover { opacity: .8; text-decoration: underline; }
.boss-name { color: var(--text-bright); font-weight: 600; }
.row-actions { display: flex; gap: 6px; flex-wrap: wrap; }
.link-btn {
  background: none; border: 1px solid var(--border); color: var(--text-dim);
  padding: 3px 9px; border-radius: 6px; font-size: 12px; cursor: pointer; transition: all .2s;
}
.link-btn:hover { border-color: var(--accent); color: var(--accent); }
.link-btn.danger:hover { border-color: var(--red); color: var(--red); }
.link-btn:disabled { opacity: .5; cursor: default; }
.check-tag {
  display: inline-block; padding: 2px 8px; border-radius: 4px; font-size: 11px;
  background: var(--bg-3); color: var(--text-dim);
}
.check-tag.pass { background: rgba(97,224,126,.12); color: var(--green); }
.check-tag.fail { background: rgba(240,128,128,.12); color: var(--red); }
.check-tag.none { opacity: .6; }
.filter-bar { display: flex; gap: 10px; align-items: center; margin-bottom: 14px; flex-wrap: wrap; }
.col-check { width: 36px; text-align: center; }
.col-check input { accent-color: var(--accent); cursor: pointer; }
.sel-count { color: var(--accent); font-size: 13px; }
.row-selected { background: rgba(200,161,92,.08); }

.modal-overlay {
  position: fixed; inset: 0; background: rgba(0,0,0,.55); z-index: 400;
  display: flex; align-items: flex-start; justify-content: center; padding: 60px 20px; overflow-y: auto;
}
.modal-box {
  width: 100%; max-width: 560px; background: var(--bg-2); border: 1px solid var(--border);
  border-radius: 12px; box-shadow: 0 16px 48px rgba(0,0,0,.5); overflow: hidden;
}
.modal-box.small { max-width: 460px; }
.modal-header { display: flex; justify-content: space-between; align-items: center; padding: 16px 20px; border-bottom: 1px solid var(--border); }
.modal-header h3 { font-size: 15px; color: var(--text-bright); }
.close { background: none; border: none; color: var(--text-dim); font-size: 16px; cursor: pointer; }
.close:hover { color: var(--red); }
.modal-body { padding: 18px 20px; display: flex; flex-direction: column; gap: 12px; }
.modal-footer { display: flex; justify-content: flex-end; gap: 10px; padding: 14px 20px; border-top: 1px solid var(--border); }
.field { display: flex; flex-direction: column; gap: 6px; }
.field-row { display: flex; gap: 12px; }
.field-row .field { flex: 1; }
.field label { color: var(--text-dim); font-size: 12px; }
.input {
  background: var(--bg-3); border: 1px solid var(--border); color: var(--text);
  padding: 8px 12px; border-radius: 6px; font-size: 13px; outline: none;
}
.input:focus { border-color: var(--accent); }

/* 详情弹窗样式 */
.detail-section { margin-bottom: 20px; }
.detail-title {
  font-size: 14px; color: var(--text-bright); margin-bottom: 12px;
  padding-bottom: 8px; border-bottom: 1px solid var(--border);
}
.detail-grid {
  display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px;
}
.detail-field { display: flex; flex-direction: column; gap: 4px; }
.detail-field label { color: var(--text-dim); font-size: 12px; }
.detail-value { color: var(--text); font-size: 13px; }
.drop-table { width: 100%; border-collapse: collapse; margin-top: 8px; }
.drop-table th { text-align: left; padding: 8px 10px; color: var(--text-dim); font-size: 12px; border-bottom: 1px solid var(--border); }
.drop-table td { padding: 8px 10px; border-bottom: 1px solid rgba(42,46,58,.5); font-size: 13px; }

.pagination {
  display: flex; align-items: center; justify-content: center; gap: 16px;
  padding: 16px 0; border-top: 1px solid var(--border);
}
.page-info { color: var(--text-dim); font-size: 13px; }
.drop-add { display: flex; gap: 8px; margin-bottom: 14px; align-items: flex-start; }
.drop-add .el-select { flex: 1; }
.item-table { width: 100%; border-collapse: collapse; }
</style>
