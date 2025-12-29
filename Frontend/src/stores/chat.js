import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { sendMessage, getHistory, getSessions, deleteSession, getWelcome } from '@/api/agent'

export const useChatStore = defineStore('chat', () => {
  // 状态
  const messages = ref([])
  const sessions = ref([])
  const currentSessionId = ref(null)
  const isLoading = ref(false)
  const error = ref(null)

  // 计算属性
  const hasMessages = computed(() => messages.value.length > 0)

  // 生成UUID
  const generateUUID = () => {
    return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, function(c) {
      const r = Math.random() * 16 | 0
      const v = c === 'x' ? r : (r & 0x3 | 0x8)
      return v.toString(16)
    })
  }

  // 初始化欢迎消息
  const initWelcome = async () => {
    try {
      const response = await getWelcome()
      messages.value = [{
        id: Date.now(),
        role: 'assistant',
        content: response.message,
        timestamp: new Date().toISOString()
      }]
    } catch (e) {
      // 使用默认欢迎消息
      messages.value = [{
        id: Date.now(),
        role: 'assistant',
        content: `您好！我是五矿集团ERP智能助手。

我可以帮您：
📦 **查询库存** - "查询铜矿石的库存"
📋 **查询订单** - "查看最近的采购订单"
🏢 **查询供应商** - "列出A级供应商"
📊 **数据分析** - "分析本月采购情况"
✅ **审批查询** - "查看待审批的单据"

请问有什么可以帮您的？`,
        timestamp: new Date().toISOString()
      }]
    }
  }

  // 发送消息
  const send = async (content) => {
    if (!content.trim() || isLoading.value) return

    // 添加用户消息
    const userMessage = {
      id: Date.now(),
      role: 'user',
      content: content.trim(),
      timestamp: new Date().toISOString()
    }
    messages.value.push(userMessage)

    // 设置加载状态
    isLoading.value = true
    error.value = null

    try {
      // 调用API
      const response = await sendMessage(content, currentSessionId.value)

      // 更新会话ID
      if (!currentSessionId.value) {
        currentSessionId.value = response.session_id
      }

      // 添加助手回复
      const assistantMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        content: response.reply,
        timestamp: new Date().toISOString(),
        toolsUsed: response.tools_used || [],
        data: response.data
      }
      messages.value.push(assistantMessage)

    } catch (e) {
      error.value = e.message || '发送消息失败，请稍后重试'
      // 添加错误消息
      messages.value.push({
        id: Date.now() + 1,
        role: 'assistant',
        content: `抱歉，处理您的请求时遇到了问题：${error.value}\n\n请稍后重试，或尝试简化您的问题。`,
        timestamp: new Date().toISOString(),
        isError: true
      })
    } finally {
      isLoading.value = false
    }
  }

  // 加载会话列表
  const loadSessions = async () => {
    try {
      const response = await getSessions()
      sessions.value = response.sessions || []
    } catch (e) {
      console.error('加载会话列表失败:', e)
    }
  }

  // 加载会话历史
  const loadHistory = async (sessionId) => {
    try {
      isLoading.value = true
      const response = await getHistory(sessionId)
      currentSessionId.value = sessionId

      messages.value = (response.messages || []).map(msg => ({
        id: msg.id,
        role: msg.role,
        content: msg.content,
        timestamp: msg.created_at,
        toolsUsed: msg.tools_used
      }))
    } catch (e) {
      console.error('加载历史失败:', e)
    } finally {
      isLoading.value = false
    }
  }

  // 新建会话
  const newSession = () => {
    currentSessionId.value = null
    messages.value = []
    initWelcome()
  }

  // 删除会话
  const removeSession = async (sessionId) => {
    try {
      await deleteSession(sessionId)
      sessions.value = sessions.value.filter(s => s.session_id !== sessionId)
      if (currentSessionId.value === sessionId) {
        newSession()
      }
    } catch (e) {
      console.error('删除会话失败:', e)
    }
  }

  // 清空消息
  const clearMessages = () => {
    messages.value = []
    initWelcome()
  }

  return {
    // 状态
    messages,
    sessions,
    currentSessionId,
    isLoading,
    error,
    // 计算属性
    hasMessages,
    // 方法
    initWelcome,
    send,
    loadSessions,
    loadHistory,
    newSession,
    removeSession,
    clearMessages
  }
})
