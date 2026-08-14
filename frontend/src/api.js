// 后端 API 封装（统一处理 {code, msg, data} 响应结构）
const BASE = '/api'

async function api(path, opts = {}) {
  const res = await fetch(BASE + path, {
    headers: opts.body ? { 'Content-Type': 'application/json' } : {},
    ...opts,
  })
  const body = await res.json()
  if (body.code !== 0) {
    const err = new Error(body.msg || '请求失败')
    err.code = body.code
    throw err
  }
  return body.data
}

export const getStrategies = (server = 'en') => api('/strategies?server=' + server)
export const getStrategy = (strategyUuid, server = 'en') =>
  api('/strategies/' + encodeURIComponent(strategyUuid) + '?server=' + server)
export const createStrategy = (payload) =>
  api('/strategies', { method: 'POST', body: JSON.stringify(payload) })
export const updateStrategy = (strategyUuid, payload) =>
  api('/strategies/' + encodeURIComponent(strategyUuid), { method: 'PUT', body: JSON.stringify(payload) })
export const deleteStrategy = (strategyUuid) =>
  api('/strategies/' + encodeURIComponent(strategyUuid), { method: 'DELETE' })

export const getItems = (params = {}) => {
  const qs = new URLSearchParams()
  if (params.page) qs.set('page', params.page)
  if (params.pageSize) qs.set('page_size', params.pageSize)
  if (params.nameCn) qs.set('name_cn', params.nameCn)
  if (params.nameEn) qs.set('name_en', params.nameEn)
  if (params.itemTypeEn) qs.set('item_type_en', params.itemTypeEn)
  if (params.checkStatus) qs.set('check_status', params.checkStatus)
  const q = qs.toString()
  return api('/items' + (q ? '?' + q : ''))
}

export const getItemTypeStats = () => api('/items/type-stats')
export const getItemTypeOptions = () => api('/items/type-options')
export const getItemTypeGroups = () => api('/items/type-groups')
export const getItem = (itemUuid) => api('/items/' + encodeURIComponent(itemUuid))
export const createItem = (payload) => api('/items', { method: 'POST', body: JSON.stringify(payload) })
export const updateItem = (itemUuid, payload) =>
  api('/items/' + encodeURIComponent(itemUuid), { method: 'PUT', body: JSON.stringify(payload) })
export const deleteItem = (itemUuid) =>
  api('/items/' + encodeURIComponent(itemUuid), { method: 'DELETE' })

export const getBosses = () => api('/bosses')
export const getBoss = (bossUuid) => api('/bosses/' + encodeURIComponent(bossUuid))
export const createBoss = (payload) => api('/bosses', { method: 'POST', body: JSON.stringify(payload) })
export const updateBoss = (bossUuid, payload) =>
  api('/bosses/' + encodeURIComponent(bossUuid), { method: 'PUT', body: JSON.stringify(payload) })
export const deleteBoss = (bossUuid) =>
  api('/bosses/' + encodeURIComponent(bossUuid), { method: 'DELETE' })

export const getItemDrops = (params = {}) => {
  const qs = new URLSearchParams()
  if (params.itemUuid) qs.set('item_uuid', params.itemUuid)
  if (params.bossUuid) qs.set('boss_uuid', params.bossUuid)
  const q = qs.toString()
  return api('/item-drops' + (q ? '?' + q : ''))
}
export const createItemDrop = (payload) => api('/item-drops', { method: 'POST', body: JSON.stringify(payload) })
export const updateItemDrop = (dropId, payload) =>
  api('/item-drops/' + dropId, { method: 'PUT', body: JSON.stringify(payload) })
export const deleteItemDrop = (dropId) => api('/item-drops/' + dropId, { method: 'DELETE' })

export const getCurrentPrice = (itemNameEn, server = 'en') =>
  api('/prices/' + encodeURIComponent(itemNameEn) + '?server=' + server)

export const getCurrentPriceByUuid = (itemUuid, server = 'en') =>
  api('/prices/by-uuid/' + encodeURIComponent(itemUuid) + '?server=' + server)

export const getPriceHistory = (itemNameEn, server = 'en', days = 7) =>
  api('/prices/' + encodeURIComponent(itemNameEn) + '/history?server=' + server + '&days=' + days)
export const getPriceHistoryBatch = (itemUuids, server = 'en', days = 7) =>
  api('/prices/history', {
    method: 'POST',
    body: JSON.stringify({ item_uuids: itemUuids, server, days }),
  })

export const refreshPrices = (server = 'en', strategyUuid = null) =>
  api('/prices/refresh', {
    method: 'POST',
    body: JSON.stringify({ server, strategy_uuid: strategyUuid }),
  })

export const checkPrices = (items, server = 'en') =>
  api('/prices/check', {
    method: 'POST',
    body: JSON.stringify({ server, items }),
  })

export default { getStrategies, getStrategy, getCurrentPrice, getPriceHistory, refreshPrices, checkPrices }
