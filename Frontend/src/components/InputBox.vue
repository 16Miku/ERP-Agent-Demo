<template>
  <div class="input-box">
    <div class="input-wrapper">
      <el-input
        v-model="inputValue"
        type="textarea"
        :rows="1"
        :autosize="{ minRows: 1, maxRows: 4 }"
        placeholder="请输入您的问题..."
        :disabled="disabled"
        @keydown.enter.exact.prevent="handleSend"
        resize="none"
      />
      <el-button
        type="primary"
        :icon="Promotion"
        :disabled="disabled || !inputValue.trim()"
        @click="handleSend"
        circle
      />
    </div>

    <!-- 快捷提问 -->
    <div class="quick-questions">
      <el-tag
        v-for="question in quickQuestions"
        :key="question"
        @click="handleQuickQuestion(question)"
        class="quick-tag"
        effect="plain"
      >
        {{ question }}
      </el-tag>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { Promotion } from '@element-plus/icons-vue'

const props = defineProps({
  disabled: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['send'])

const inputValue = ref('')

// 快捷提问列表
const quickQuestions = [
  '查询铜矿石库存',
  '最近的采购订单',
  'A级供应商有哪些',
  '库存预警',
  '待审批单据'
]

// 发送消息
const handleSend = () => {
  if (!inputValue.value.trim() || props.disabled) return

  emit('send', inputValue.value.trim())
  inputValue.value = ''
}

// 快捷提问
const handleQuickQuestion = (question) => {
  if (props.disabled) return
  emit('send', question)
}
</script>

<style scoped lang="scss">
.input-box {
  .input-wrapper {
    display: flex;
    gap: 12px;
    align-items: flex-end;

    :deep(.el-textarea__inner) {
      padding: 12px 16px;
      font-size: 14px;
      line-height: 1.5;
      border-radius: 12px;

      &:focus {
        box-shadow: 0 0 0 2px rgba(64, 158, 255, 0.2);
      }
    }

    .el-button {
      width: 44px;
      height: 44px;
      font-size: 18px;
    }
  }

  .quick-questions {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-top: 12px;

    .quick-tag {
      cursor: pointer;
      transition: all 0.2s;

      &:hover {
        background: #ecf5ff;
        border-color: #409eff;
        color: #409eff;
      }
    }
  }
}
</style>
