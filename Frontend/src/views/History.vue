<template>
  <div class="history-container">
    <div class="header">
      <h1>对话历史</h1>
      <el-button @click="$router.push('/')">
        <el-icon><Back /></el-icon>
        返回对话
      </el-button>
    </div>

    <div class="session-grid">
      <el-card
        v-for="session in chatStore.sessions"
        :key="session.session_id"
        class="session-card"
        @click="handleViewSession(session.session_id)"
      >
        <template #header>
          <div class="card-header">
            <span class="session-id">{{ session.session_id.slice(0, 8) }}...</span>
            <el-button
              type="danger"
              text
              size="small"
              @click.stop="handleDeleteSession(session.session_id)"
            >
              <el-icon><Delete /></el-icon>
            </el-button>
          </div>
        </template>
        <div class="card-body">
          <p class="last-message">{{ session.last_message || '暂无消息' }}</p>
          <div class="card-footer">
            <span class="message-count">{{ session.message_count }} 条消息</span>
            <span class="time">{{ formatTime(session.created_at) }}</span>
          </div>
        </div>
      </el-card>
    </div>

    <el-empty v-if="chatStore.sessions.length === 0" description="暂无对话记录" />
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Back, Delete } from '@element-plus/icons-vue'
import { ElMessageBox, ElMessage } from 'element-plus'
import { useChatStore } from '@/stores/chat'

const router = useRouter()
const chatStore = useChatStore()

const formatTime = (timestamp) => {
  if (!timestamp) return ''
  return new Date(timestamp).toLocaleString()
}

const handleViewSession = (sessionId) => {
  chatStore.loadHistory(sessionId)
  router.push('/')
}

const handleDeleteSession = async (sessionId) => {
  try {
    await ElMessageBox.confirm('确定删除这个对话吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await chatStore.removeSession(sessionId)
    ElMessage.success('删除成功')
  } catch (e) {
    // 取消删除
  }
}

onMounted(() => {
  chatStore.loadSessions()
})
</script>

<style scoped lang="scss">
.history-container {
  padding: 24px;
  max-width: 1200px;
  margin: 0 auto;

  .header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 24px;

    h1 {
      font-size: 24px;
      color: #303133;
      margin: 0;
    }
  }

  .session-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
    gap: 16px;
  }

  .session-card {
    cursor: pointer;
    transition: all 0.2s;

    &:hover {
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    }

    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;

      .session-id {
        font-family: monospace;
        color: #909399;
      }
    }

    .card-body {
      .last-message {
        font-size: 14px;
        color: #606266;
        margin: 0 0 12px 0;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }

      .card-footer {
        display: flex;
        justify-content: space-between;
        font-size: 12px;
        color: #909399;
      }
    }
  }
}
</style>
