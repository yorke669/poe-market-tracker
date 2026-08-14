<script setup>
import { ref, computed, onMounted, inject, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { getStrategies, getStrategy, deleteStrategy } from '../api'
import { useCurrency } from '../composables/useCurrency'
import StrategyForm from '../components/StrategyForm.vue'

const { fmt, showToast } = useCurrency()
const router = useRouter()

const strategies = ref([])
const loading = ref(true)
const currentCat = ref('all')
const searchKey = ref('')
const cats = computed(() => [...new Set(strategies.value.map((s) => s.category))])

// 表单：show=false 隐藏；editing=null 新增；editing=uuid 编辑
const showForm = ref(false)
const editing = ref(null)
const formRef = ref(null)
const formLoading = ref(false)

const filtered = computed(() => {
  let list = strategies.value.slice()
  if (currentCat.value !== 'all') list = list.filter((s) => s.category === currentCat.value)
  const k = searchKey.value.trim().toLowerCase()
  if (k) list = list.filter((s) => s.name.toLowerCase().includes(k) || s.category.toLowerCase().includes(k))
  return list
})

const totalItems = computed(() => {
  const set = new Set()
  strategies.value.forEach((s) => (s.items || []).forEach((i) => set.add(i.query_name_en)))
  return set.size
})

async function load() {
  loading.value = true
  try {
    strategies.value = await getStrategies()
  } catch (e) {
    showToast('加载策略失败: ' + e.message, true)
  }
  loading.value = false
}

function openDetail(id) {
  router.push('/strategy/' + id)
}

// 新增策略：打开表单（新增模式）
function openCreateForm() {
  editing.value = null
  showForm.value = true
}

// 编辑策略：加载策略详情后交给表单预填
async function openEditForm(uuid) {
  formLoading.value = true
  try {
    const s = await getStrategy(uuid)
    editing.value = uuid
    showForm.value = true
    // 等表单挂载后再填充
    await nextTick()
    formRef.value && formRef.value.startEdit(s)
  } catch (e) {
    showToast('加载策略失败: ' + e.message, true)
  }
  formLoading.value = false
}

async function removeStrategy(uuid, name) {
  if (!window.confirm(`确定删除策略「${name}」吗？`)) return
  try {
    await deleteStrategy(uuid)
    showToast(`策略「${name}」已删除`)
    await load()
  } catch (e) {
    showToast('删除失败: ' + e.message, true)
  }
}

function onFormSaved() {
  showForm.value = false
  load()
}

function onFormCancel() {
  showForm.value = false
}

onMounted(load)
</script>

<template>
  <div class="container">
    <div class="page-title">
      <div>
        <h1>策略库</h1>
        <p>Boss 策略 · 刷图策略 · 做装策略，实时价格计算期望收益</p>
      </div>
      <div class="title-actions">
        <button class="btn" @click="openCreateForm">＋ 新增策略</button>
      </div>
    </div>

    <div class="stats-row">
      <div class="stat-card"><div class="label">策略总数</div><div class="value">{{ strategies.length }}</div><div class="sub">已收录</div></div>
      <div class="stat-card"><div class="label">物品总数</div><div class="value">{{ totalItems }}</div><div class="sub">去重</div></div>
      <div class="stat-card"><div class="label">分类</div><div class="value" style="font-size:18px">{{ cats.length }}</div><div class="sub">策略分类</div></div>
    </div>

    <div class="filter-bar">
      <span class="label">分类</span>
      <button class="filter-tab" :class="{ active: currentCat === 'all' }" @click="currentCat = 'all'">全部</button>
      <button v-for="c in cats" :key="c" class="filter-tab" :class="{ active: currentCat === c }" @click="currentCat = c">{{ c }}</button>
      <div class="filter-spacer"></div>
      <input class="filter-search" type="text" placeholder="搜索策略..." v-model="searchKey" />
    </div>

    <div class="table-wrap">
      <table>
        <thead>
          <tr><th>策略</th><th>物品数</th><th>成本项</th><th>收入项</th><th>分类</th><th>操作</th></tr>
        </thead>
        <tbody>
          <tr v-if="loading"><td class="empty-cell" colspan="6">加载中...</td></tr>
          <tr v-else-if="filtered.length === 0"><td class="empty-cell" colspan="6">暂无策略</td></tr>
          <tr v-for="s in filtered" :key="s.strategy_uuid" style="cursor:pointer" @click="openDetail(s.strategy_uuid)">
            <td>
              <div style="display:flex;flex-direction:column;gap:3px;min-width:200px">
                <span style="color:var(--text-bright);font-weight:600;font-size:15px">
                  <span class="cat-tag">{{ s.category }}</span>{{ s.name }}
                </span>
                <span style="color:var(--text-dim);font-size:11px">{{ s.author || '-' }} · {{ (s.items || []).length }} 物品</span>
              </div>
            </td>
            <td>{{ (s.items || []).length }}</td>
            <td style="color:var(--red)">{{ (s.items || []).filter(i => i.is_input).length }} 项</td>
            <td style="color:var(--green)">{{ (s.items || []).filter(i => !i.is_input).length }} 项</td>
            <td style="color:var(--text-dim)">{{ s.category }}</td>
            <td>
              <div class="row-actions">
                <button class="link-btn" :disabled="formLoading" @click.stop="openEditForm(s.strategy_uuid)">修改</button>
                <button class="link-btn danger" @click.stop="removeStrategy(s.strategy_uuid, s.name)">删除</button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- 新增 / 编辑策略 Modal 浮框 -->
    <transition name="fade">
      <div v-if="showForm" class="modal-overlay" @click.self="onFormCancel">
        <div class="modal-box">
          <StrategyForm
            ref="formRef"
            :editing="editing"
            @saved="onFormSaved"
            @cancel="onFormCancel"
          />
        </div>
      </div>
    </transition>
  </div>
</template>

<style scoped>
.filter-bar {
  display: flex; align-items: center; gap: 10px; margin-bottom: 14px; flex-wrap: wrap;
  padding: 10px 14px; background: var(--bg-2); border: 1px solid var(--border); border-radius: var(--radius);
}
.title-actions { display: flex; gap: 10px; }
.row-actions { display: flex; gap: 8px; }
.link-btn {
  background: none; border: 1px solid var(--border); color: var(--text-dim);
  padding: 4px 10px; border-radius: 6px; font-size: 12px; cursor: pointer; transition: all .2s;
}
.link-btn:hover { border-color: var(--accent); color: var(--accent); }
.link-btn.danger:hover { border-color: var(--red); color: var(--red); }
.link-btn:disabled { opacity: .5; cursor: default; }
.filter-bar .label { color: var(--text-dim); font-size: 12px; margin-right: 6px; }

/* 策略表单 Modal 浮框 */
.modal-overlay {
  position: fixed; inset: 0; background: rgba(0,0,0,.55); z-index: 300;
  display: flex; align-items: flex-start; justify-content: center;
  padding: 40px 20px; overflow-y: auto;
}
.modal-box {
  width: 100%; max-width: 880px;
  background: var(--bg-2); border: 1px solid var(--border); border-radius: 12px;
  box-shadow: 0 16px 48px rgba(0,0,0,.5);
  padding: 24px;
}
.fade-enter-active, .fade-leave-active { transition: opacity .2s; }
.fade-enter-from, .fade-leave-to { opacity: 0; }
.filter-tab {
  background: transparent; border: 1px solid var(--border);
  color: var(--text-dim); padding: 5px 14px; border-radius: 16px;
  font-size: 12px; cursor: pointer; transition: all .2s;
}
.filter-tab:hover { border-color: var(--border-hover); color: var(--text); }
.filter-tab.active {
  background: linear-gradient(135deg, rgba(200, 161, 92, .18), rgba(200, 161, 92, .06));
  border-color: var(--accent); color: var(--accent); font-weight: 600;
}
.filter-spacer { flex: 1; }
.filter-search {
  background: var(--bg-3); border: 1px solid var(--border);
  color: var(--text); padding: 5px 12px; border-radius: 6px;
  font-size: 12px; outline: none;
}
.filter-search:focus { border-color: var(--accent); }
</style>
