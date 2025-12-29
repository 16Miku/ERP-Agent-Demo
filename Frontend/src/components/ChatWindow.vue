<template>
  <div class="chat-window" ref="chatWindowRef">
    <div class="message-list" ref="messageListRef">
      <div
        v-for="message in chatStore.messages"
        :key="message.id"
        class="message-item"
        :class="message.role"
      >
        <!-- 头像 -->
        <div class="message-avatar" :class="message.role">
          <el-icon v-if="message.role === 'user'"><User /></el-icon>
          <el-icon v-else><Service /></el-icon>
        </div>

        <!-- 消息内容 -->
        <div class="message-body">
          <div
            class="message-content"
            :class="{ error: message.isError }"
            v-html="renderMarkdown(message.content)"
          ></div>

          <!-- 工具调用标签 -->
          <div v-if="message.toolsUsed?.length" class="tools-used">
            <el-tag
              v-for="tool in message.toolsUsed"
              :key="tool"
              size="small"
              type="info"
            >
              {{ formatToolName(tool) }}
            </el-tag>
          </div>

          <!-- 数据展示 -->
          <DataCard v-if="message.data" :data="message.data" />
        </div>
      </div>

      <!-- 加载中 -->
      <div v-if="chatStore.isLoading" class="message-item assistant">
        <div class="message-avatar assistant">
          <el-icon><Service /></el-icon>
        </div>
        <div class="message-body">
          <div class="message-content loading">
            <div class="loading-dots">
              <span></span>
              <span></span>
              <span></span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, nextTick, onMounted } from 'vue'
import { User, Service } from '@element-plus/icons-vue'
import { marked } from 'marked'
import { useChatStore } from '@/stores/chat'
import DataCard from './DataCard.vue'

const chatStore = useChatStore()
const messageListRef = ref(null)

// 配置marked
marked.setOptions({
  breaks: true,
  gfm: true
})

// 渲染Markdown
const renderMarkdown = (content) => {
  if (!content) return ''
  return marked(content)
}

// 格式化工具名称
const formatToolName = (name) => {
  const nameMap = {
    'query_inventory': '库存查询',
    'check_stock_warning': '库存预警',
    'get_inventory_summary': '库存汇总',
    'query_orders': '订单查询',
    'get_order_detail': '订单详情',
    'create_order': '创建订单',
    'get_order_statistics': '订单统计',
    'query_suppliers': '供应商查询',
    'get_supplier_detail': '供应商详情',
    'get_supplier_ranking': '供应商排名',
    'analyze_inventory': '库存分析',
    'analyze_purchase': '采购分析',
    'query_approvals': '审批查询',
    'generate_report': '生成报表'
  }
  return nameMap[name] || name
}

// 滚动到底部
const scrollToBottom = () => {
  nextTick(() => {
    if (messageListRef.value) {
      messageListRef.value.scrollTop = messageListRef.value.scrollHeight
    }
  })
}

// 监听消息变化
watch(
  () => chatStore.messages.length,
  () => {
    scrollToBottom()
  }
)

// 监听加载状态
watch(
  () => chatStore.isLoading,
  () => {
    scrollToBottom()
  }
)

onMounted(() => {
  scrollToBottom()
})
</script>

<style scoped lang="scss">
.chat-window {
  height: 100%;
  overflow: hidden;
}

.message-list {
  height: 100%;
  overflow-y: auto;
  padding: 20px;
}

.message-item {
  display: flex;
  margin-bottom: 24px;
  animation: fadeIn 0.3s ease;

  &.user {
    flex-direction: row-reverse;

    .message-body {
      align-items: flex-end;
    }

    .message-content {
      background: linear-gradient(135deg, #409eff 0%, #53a8ff 100%);
      color: #fff;
      border-radius: 16px 4px 16px 16px;
    }
  }

  &.assistant {
    .message-content {
      background: #fff;
      color: #303133;
      border-radius: 4px 16px 16px 16px;
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
    }
  }
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.message-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  flex-shrink: 0;

  &.user {
    background: linear-gradient(135deg, #409eff 0%, #53a8ff 100%);
    color: #fff;
    margin-left: 12px;
  }

  &.assistant {
    background: linear-gradient(135deg, #67c23a 0%, #85ce61 100%);
    color: #fff;
    margin-right: 12px;
  }
}

.message-body {
  display: flex;
  flex-direction: column;
  max-width: 70%;
}

.message-content {
  padding: 14px 18px;
  line-height: 1.7;
  word-break: break-word;
  font-size: 14px;

  &.error {
    border: 1px solid #f56c6c;
    background: #fef0f0 !important;
    color: #f56c6c !important;
  }

  &.loading {
    padding: 12px 18px;
  }

  :deep(h1), :deep(h2), :deep(h3), :deep(h4), :deep(h5), :deep(h6) {
    margin-top: 16px;
    margin-bottom: 8px;
    font-weight: 600;

    &:first-child {
      margin-top: 0;
    }
  }

  :deep(p) {
    margin-bottom: 8px;

    &:last-child {
      margin-bottom: 0;
    }
  }

  :deep(ul), :deep(ol) {
    padding-left: 20px;
    margin-bottom: 8px;
  }

  :deep(code) {
    background: rgba(0, 0, 0, 0.08);
    padding: 2px 6px;
    border-radius: 4px;
    font-family: 'Consolas', 'Monaco', monospace;
    font-size: 13px;
  }

  :deep(pre) {
    background: #2d2d2d;
    color: #f8f8f2;
    padding: 12px;
    border-radius: 8px;
    overflow-x: auto;
    margin: 10px 0;

    code {
      background: none;
      padding: 0;
      color: inherit;
    }
  }

  :deep(table) {
    border-collapse: collapse;
    width: 100%;
    margin: 10px 0;
    font-size: 13px;

    th, td {
      border: 1px solid #dcdfe6;
      padding: 8px 12px;
      text-align: left;
    }

    th {
      background: #f5f7fa;
      font-weight: 600;
    }
  }

  :deep(strong) {
    font-weight: 600;
  }

  :deep(em) {
    font-style: italic;
  }
}

.tools-used {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-top: 8px;
}

.loading-dots {
  display: flex;
  gap: 4px;
  padding: 4px 0;

  span {
    width: 8px;
    height: 8px;
    background: #909399;
    border-radius: 50%;
    animation: loading-bounce 1.4s infinite ease-in-out both;

    &:nth-child(1) { animation-delay: -0.32s; }
    &:nth-child(2) { animation-delay: -0.16s; }
    &:nth-child(3) { animation-delay: 0s; }
  }
}

@keyframes loading-bounce {
  0%, 80%, 100% {
    transform: scale(0);
  }
  40% {
    transform: scale(1);
  }
}
</style>
