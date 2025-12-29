<template>
  <div class="home-container">
    <!-- 侧边栏 -->
    <aside class="sidebar">
      <div class="sidebar-header">
        <div class="logo">
          <div class="logo-icon">
            <el-icon><Box /></el-icon>
          </div>
          <div class="logo-text">
            <h1>五矿ERP</h1>
            <p>智能助手</p>
          </div>
        </div>
      </div>

      <div class="sidebar-content">
        <el-button
          type="primary"
          class="new-chat-btn"
          @click="handleNewChat"
          :icon="Plus"
          style="width: 100%"
        >
          新建对话
        </el-button>

        <div class="session-list">
          <div
            v-for="session in chatStore.sessions"
            :key="session.session_id"
            class="session-item"
            :class="{ active: session.session_id === chatStore.currentSessionId }"
            @click="handleSelectSession(session.session_id)"
          >
            <div class="session-title">
              <el-icon><ChatDotRound /></el-icon>
              {{ session.last_message || '新对话' }}
            </div>
            <div class="session-time">
              {{ formatTime(session.created_at) }}
            </div>
          </div>
        </div>
      </div>

      <div class="sidebar-footer">
        <el-button text @click="handleRefreshSessions">
          <el-icon><Refresh /></el-icon>
          刷新列表
        </el-button>
      </div>
    </aside>

    <!-- 主内容区 -->
    <main class="main-content">
      <!-- 聊天区域 -->
      <div class="chat-area">
        <ChatWindow />
      </div>

      <!-- 输入区域 -->
      <div class="input-area">
        <InputBox @send="handleSend" :disabled="chatStore.isLoading" />
      </div>
    </main>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { Plus, ChatDotRound, Refresh, Box } from '@element-plus/icons-vue'
import { useChatStore } from '@/stores/chat'
import ChatWindow from '@/components/ChatWindow.vue'
import InputBox from '@/components/InputBox.vue'

const chatStore = useChatStore()

// 格式化时间
const formatTime = (timestamp) => {
  if (!timestamp) return ''
  const date = new Date(timestamp)
  const now = new Date()
  const diff = now - date

  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return `${Math.floor(diff / 60000)}分钟前`
  if (diff < 86400000) return `${Math.floor(diff / 3600000)}小时前`
  return date.toLocaleDateString()
}

// 新建对话
const handleNewChat = () => {
  chatStore.newSession()
}

// 选择会话
const handleSelectSession = (sessionId) => {
  chatStore.loadHistory(sessionId)
}

// 刷新会话列表
const handleRefreshSessions = () => {
  chatStore.loadSessions()
}

// 发送消息
const handleSend = (message) => {
  chatStore.send(message)
}

// 初始化
onMounted(() => {
  chatStore.initWelcome()
  chatStore.loadSessions()
})
</script>

<style scoped lang="scss">
.home-container {
  display: flex;
  height: 100vh;
  overflow: hidden;
}

.sidebar {
  width: 280px;
  background: #fff;
  border-right: 1px solid #ebeef5;
  display: flex;
  flex-direction: column;

  .sidebar-header {
    padding: 20px;
    border-bottom: 1px solid #ebeef5;

    .logo {
      display: flex;
      align-items: center;
      gap: 12px;

      .logo-icon {
        width: 40px;
        height: 40px;
        background: linear-gradient(135deg, #409eff 0%, #53a8ff 100%);
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #fff;
        font-size: 20px;
      }

      .logo-text {
        h1 {
          font-size: 18px;
          font-weight: 600;
          color: #303133;
          margin: 0;
        }

        p {
          font-size: 12px;
          color: #909399;
          margin: 2px 0 0 0;
        }
      }
    }
  }

  .sidebar-content {
    flex: 1;
    overflow-y: auto;
    padding: 16px;

    .new-chat-btn {
      margin-bottom: 16px;
    }

    .session-list {
      .session-item {
        padding: 12px;
        border-radius: 8px;
        cursor: pointer;
        margin-bottom: 8px;
        transition: all 0.2s;

        &:hover {
          background: #f5f7fa;
        }

        &.active {
          background: #ecf5ff;
        }

        .session-title {
          display: flex;
          align-items: center;
          gap: 8px;
          font-size: 14px;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
          color: #303133;
        }

        .session-time {
          font-size: 12px;
          color: #909399;
          margin-top: 4px;
          margin-left: 22px;
        }
      }
    }
  }

  .sidebar-footer {
    padding: 12px 16px;
    border-top: 1px solid #ebeef5;
    text-align: center;
  }
}

.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  background: #f5f7fa;

  .chat-area {
    flex: 1;
    overflow: hidden;
  }

  .input-area {
    padding: 16px 20px;
    background: #fff;
    border-top: 1px solid #ebeef5;
  }
}
</style>
