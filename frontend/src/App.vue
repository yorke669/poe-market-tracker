<script setup>
import { ref, reactive, provide, readonly } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()

// 全局状态
const currency = ref('divine') // divine | chaos
const server = ref('en')       // en=国际服 | cn=国服
const toast = reactive({ show: false, msg: '', error: false })
let toastTimer = null

function showToast(msg, isError = false) {
  toast.msg = msg
  toast.error = isError
  toast.show = true
  clearTimeout(toastTimer)
  toastTimer = setTimeout(() => (toast.show = false), 2500)
}

function setCurrency(c) {
  currency.value = c
}

function setServer(s) {
  server.value = s
}

function openStrategy(id) {
  router.push('/strategy/' + id)
}

provide('currency', readonly(currency))
provide('server', readonly(server))
provide('showToast', showToast)
provide('openStrategy', openStrategy)
</script>

<template>
  <header class="navbar">
    <router-link to="/" class="logo">
      <div class="badge">P</div>
      <span>POE 策略收益分析</span>
    </router-link>
    <nav class="nav-links">
      <router-link :to="{ name: 'list' }" :class="{ active: route.name === 'list' }">策略列表</router-link>
      <router-link :to="{ name: 'price' }" :class="{ active: route.name === 'price' }">价格追踪</router-link>
      <router-link :to="{ name: 'admin' }" :class="{ active: route.name === 'admin' }">管理后台</router-link>
    </nav>
    <div class="nav-right">
      <div class="switch-group">
        <span class="seg-label">服务器</span>
        <div class="seg-switch">
          <button :class="{ active: server === 'en' }" @click="setServer('en')">国际服</button>
          <button :class="{ active: server === 'cn' }" @click="setServer('cn')">国服</button>
        </div>
      </div>
      <div class="switch-group">
        <span class="seg-label">货币</span>
        <div class="seg-switch currency-switch">
          <button :class="{ active: currency === 'divine' }" @click="setCurrency('divine')">Divine</button>
          <button :class="{ active: currency === 'chaos' }" class="chaos" @click="setCurrency('chaos')">Chaos</button>
        </div>
      </div>
      <div class="user-chip"><span class="dot"></span>admin</div>
    </div>
  </header>

  <router-view />

  <footer>POE Strategy Analyzer · 数据来源 poe.ninja · 仅供游戏研究参考</footer>

  <transition name="fade">
    <div v-if="toast.show" class="toast" :class="{ error: toast.error }">{{ toast.msg }}</div>
  </transition>
</template>

<style scoped>
.navbar {
  position: sticky; top: 0; z-index: 100;
  background: rgba(14, 15, 19, .85);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid var(--border);
  padding: 0 24px; height: 60px;
  display: flex; align-items: center; gap: 16px;
}
.logo { display: flex; align-items: center; gap: 10px; font-size: 18px; font-weight: 700; color: var(--text-bright); cursor: pointer; text-decoration: none; }
.logo .badge {
  width: 34px; height: 34px; border-radius: 8px;
  background: linear-gradient(135deg, var(--accent), #8a6a2f);
  display: flex; align-items: center; justify-content: center;
  color: #0e0f13; font-weight: 900; font-size: 15px;
  box-shadow: 0 0 12px rgba(200, 161, 92, .4);
}
.nav-links { display: flex; gap: 4px; margin-left: 12px; }
.nav-links a { color: var(--text-dim); text-decoration: none; padding: 8px 14px; border-radius: 8px; font-size: 14px; cursor: pointer; transition: all .2s; }
.nav-links a:hover, .nav-links a.active { color: var(--text-bright); background: var(--bg-3); }
.nav-right { margin-left: auto; display: flex; align-items: center; gap: 12px; }
.switch-group { display: flex; align-items: center; gap: 6px; }
.seg-label { color: var(--text-dim); font-size: 11px; margin-right: 4px; }
.seg-switch { display: flex; border: 1px solid var(--border); border-radius: 8px; overflow: hidden; }
.seg-switch button { background: var(--bg-2); color: var(--text-dim); border: none; padding: 6px 14px; font-size: 13px; cursor: pointer; transition: all .2s; }
.seg-switch button.active { background: linear-gradient(135deg, rgba(200, 161, 92, .2), rgba(200, 161, 92, .08)); color: var(--accent); font-weight: 600; }
.currency-switch button.active.chaos { color: var(--chaos); }
.user-chip { display: flex; align-items: center; gap: 8px; background: var(--bg-3); border: 1px solid var(--border); padding: 5px 12px; border-radius: 20px; font-size: 13px; }
.user-chip .dot { width: 8px; height: 8px; border-radius: 50%; background: var(--green); }
.fade-enter-active, .fade-leave-active { transition: opacity .25s; }
.fade-enter-from, .fade-leave-to { opacity: 0; }
</style>
