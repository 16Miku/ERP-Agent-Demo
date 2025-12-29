import axios from 'axios'

// 创建axios实例
const api = axios.create({
  baseURL: '/api',
  timeout: 60000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器
api.interceptors.request.use(
  config => {
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 响应拦截器
api.interceptors.response.use(
  response => {
    return response.data
  },
  error => {
    console.error('API Error:', error)
    return Promise.reject(error)
  }
)

/**
 * 获取欢迎消息
 */
export const getWelcome = () => {
  return api.get('/welcome')
}

/**
 * 发送聊天消息
 * @param {string} message - 用户消息
 * @param {string} sessionId - 会话ID
 */
export const sendMessage = (message, sessionId = null) => {
  return api.post('/chat', {
    message,
    session_id: sessionId
  })
}

/**
 * 获取会话历史
 * @param {string} sessionId - 会话ID
 * @param {number} limit - 限制条数
 */
export const getHistory = (sessionId, limit = 50) => {
  return api.get(`/history/${sessionId}`, {
    params: { limit }
  })
}

/**
 * 删除会话
 * @param {string} sessionId - 会话ID
 */
export const deleteSession = (sessionId) => {
  return api.delete(`/history/${sessionId}`)
}

/**
 * 获取会话列表
 * @param {number} limit - 限制条数
 */
export const getSessions = (limit = 20) => {
  return api.get('/sessions', {
    params: { limit }
  })
}

/**
 * 重置会话
 * @param {string} sessionId - 会话ID
 */
export const resetSession = (sessionId) => {
  return api.post(`/reset/${sessionId}`)
}

/**
 * 健康检查
 */
export const healthCheck = () => {
  return api.get('/health')
}

export default api
