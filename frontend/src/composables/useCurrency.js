import { inject, computed } from 'vue'

export function useCurrency() {
  const currency = inject('currency')
  const server = inject('server')
  const showToast = inject('showToast')
  const unit = computed(() => (currency.value === 'divine' ? 'divine' : 'chaos'))
  const fmt = (n) => (n == null ? '-' : Number(n).toFixed(2))
  return { currency, server, unit, fmt, showToast }
}
