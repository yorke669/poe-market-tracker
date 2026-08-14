<script setup>
import { computed } from 'vue'

// 接收单条或多条系列数据
// series: [{ name, color, data: [number...] }]
const props = defineProps({
  series: { type: Array, default: () => [] },
})

const W = 720, H = 260, padL = 50, padB = 30, padT = 16, padR = 16

const config = computed(() => {
  const all = props.series.flatMap((s) => s.data).filter((v) => v != null)
  if (all.length === 0) return null
  const max = Math.max(...all) * 1.12
  const min = Math.min(...all) * 0.88
  const range = max - min || 1
  const py = (v) => padT + (1 - (v - min) / range) * (H - padT - padB)
  return { max, min, range, py }
})

const gridLines = computed(() => {
  if (!config.value) return []
  const { max, range, py } = config.value
  const lines = []
  for (let g = 0; g <= 4; g++) {
    const y = padT + (g * (H - padT - padB)) / 4
    const val = max - g * (range / 4)
    lines.push({ y, val })
  }
  return lines
})

// 每系列按自身点数右对齐映射到 x 轴
function pxFor(len, i) {
  if (len <= 1) return padL
  return padL + (i * (W - padL - padR)) / (len - 1)
}

const labels = computed(() => {
  if (!config.value) return []
  const n = Math.max(...props.series.map((s) => s.data.length))
  const today = new Date()
  const arr = []
  for (let i = n - 1; i >= 0; i--) {
    const d = new Date(today)
    d.setDate(d.getDate() - i)
    arr.push((d.getMonth() + 1) + '/' + d.getDate())
  }
  return arr
})

function pathFor(data) {
  if (!config.value || data.length === 0) return ''
  const { py } = config.value
  const n = data.length
  let p = `M${pxFor(n, 0)} ${py(data[0])}`
  for (let i = 1; i < n; i++) p += ` L${pxFor(n, i)} ${py(data[i])}`
  return p
}

function areaFor(data) {
  if (!config.value || data.length === 0) return ''
  const { py } = config.value
  const n = data.length
  return pathFor(data) + ` L${pxFor(n, n - 1)} ${H - padB} L${pxFor(n, 0)} ${H - padB} Z`
}
</script>

<template>
  <svg v-if="config" viewBox="0 0 720 260" style="width:100%;height:auto;display:block">
    <g v-for="g in gridLines" :key="g.y">
      <line :x1="padL" :y1="g.y" :x2="W - padR" :y2="g.y" stroke="#2a2e3a" />
      <text :x="padL - 8" :y="g.y + 4" fill="#8a8fa0" font-size="11" text-anchor="end">{{ g.val.toFixed(1) }}</text>
    </g>
    <text v-for="(lb, i) in labels" :key="i" :x="pxFor(labels.length, i)" :y="H - 8" fill="#8a8fa0" font-size="11" text-anchor="middle">{{ lb }}</text>
    <template v-for="s in series" :key="s.name">
      <path :d="areaFor(s.data)" :fill="s.color" opacity="0.08" />
      <path :d="pathFor(s.data)" fill="none" :stroke="s.color" stroke-width="2.5" stroke-linejoin="round" />
      <circle v-if="s.data.length" :cx="pxFor(s.data.length, s.data.length - 1)" :cy="config.py(s.data[s.data.length - 1])" r="4" :fill="s.color" />
    </template>
  </svg>
  <div v-else class="loading-tip">暂无数据</div>
</template>
