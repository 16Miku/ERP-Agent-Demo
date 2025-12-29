<template>
  <div class="data-card" v-if="data && Object.keys(data).length > 0">
    <!-- 库存数据 -->
    <template v-if="dataType === 'inventory'">
      <div class="card-header">
        <span class="card-title">库存信息</span>
        <el-tag size="small">共 {{ inventoryItems.length }} 条</el-tag>
      </div>
      <el-table :data="inventoryItems" size="small" stripe>
        <el-table-column prop="material_name" label="物料名称" width="120" />
        <el-table-column prop="warehouse" label="仓库" width="100" />
        <el-table-column prop="quantity" label="库存量">
          <template #default="{ row }">
            {{ row.quantity }} {{ row.unit || '吨' }}
          </template>
        </el-table-column>
        <el-table-column prop="safety_stock" label="安全库存" />
        <el-table-column label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.is_low_stock ? 'danger' : 'success'" size="small">
              {{ row.is_low_stock ? '预警' : '正常' }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
    </template>

    <!-- 订单数据 -->
    <template v-else-if="dataType === 'orders'">
      <div class="card-header">
        <span class="card-title">订单列表</span>
        <el-tag size="small">共 {{ orderItems.length }} 条</el-tag>
      </div>
      <el-table :data="orderItems" size="small" stripe>
        <el-table-column prop="po_id" label="订单号" width="130" />
        <el-table-column prop="material_name" label="物料" width="100" />
        <el-table-column prop="supplier_name" label="供应商" width="120" />
        <el-table-column prop="quantity" label="数量" width="80" />
        <el-table-column prop="total_amount" label="金额">
          <template #default="{ row }">
            ¥{{ formatNumber(row.total_amount) }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small">
              {{ row.status }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
    </template>

    <!-- 供应商数据 -->
    <template v-else-if="dataType === 'suppliers'">
      <div class="card-header">
        <span class="card-title">供应商列表</span>
        <el-tag size="small">共 {{ supplierItems.length }} 条</el-tag>
      </div>
      <el-table :data="supplierItems" size="small" stripe>
        <el-table-column prop="name" label="供应商名称" />
        <el-table-column prop="rating" label="评级" width="80">
          <template #default="{ row }">
            <el-tag :type="getRatingType(row.rating)" size="small">
              {{ row.rating }}级
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="region" label="区域" width="80" />
        <el-table-column prop="contact_person" label="联系人" width="80" />
        <el-table-column prop="status" label="状态" width="80" />
      </el-table>
    </template>

    <!-- 审批数据 -->
    <template v-else-if="dataType === 'approvals'">
      <div class="card-header">
        <span class="card-title">待审批单据</span>
        <el-tag size="small">共 {{ approvalItems.length }} 条</el-tag>
      </div>
      <el-table :data="approvalItems" size="small" stripe>
        <el-table-column prop="approval_id" label="审批单号" width="130" />
        <el-table-column prop="title" label="标题" />
        <el-table-column prop="amount" label="金额" width="100">
          <template #default="{ row }">
            ¥{{ formatNumber(row.amount) }}
          </template>
        </el-table-column>
        <el-table-column prop="current_approver" label="审批人" width="100" />
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === '待审批' ? 'warning' : 'success'" size="small">
              {{ row.status }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
    </template>

    <!-- 通用JSON展示 -->
    <template v-else>
      <div class="card-header">
        <span class="card-title">数据详情</span>
      </div>
      <pre class="json-preview">{{ JSON.stringify(data, null, 2) }}</pre>
    </template>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  data: {
    type: Object,
    default: () => ({})
  }
})

// 判断数据类型
const dataType = computed(() => {
  if (!props.data) return null

  // 检查各种数据类型
  for (const key of Object.keys(props.data)) {
    const value = props.data[key]
    if (value?.items) return 'inventory'
    if (value?.orders) return 'orders'
    if (value?.suppliers) return 'suppliers'
    if (value?.approvals) return 'approvals'
  }

  // 直接检查顶层
  if (props.data.items) return 'inventory'
  if (props.data.orders) return 'orders'
  if (props.data.suppliers) return 'suppliers'
  if (props.data.approvals) return 'approvals'

  return 'generic'
})

// 提取数据
const inventoryItems = computed(() => {
  if (!props.data) return []
  for (const value of Object.values(props.data)) {
    if (value?.items) return value.items
  }
  return props.data.items || []
})

const orderItems = computed(() => {
  if (!props.data) return []
  for (const value of Object.values(props.data)) {
    if (value?.orders) return value.orders
  }
  return props.data.orders || []
})

const supplierItems = computed(() => {
  if (!props.data) return []
  for (const value of Object.values(props.data)) {
    if (value?.suppliers) return value.suppliers
  }
  return props.data.suppliers || []
})

const approvalItems = computed(() => {
  if (!props.data) return []
  for (const value of Object.values(props.data)) {
    if (value?.approvals) return value.approvals
  }
  return props.data.approvals || []
})

// 格式化数字
const formatNumber = (num) => {
  if (!num) return '0'
  return Number(num).toLocaleString('zh-CN', { minimumFractionDigits: 2 })
}

// 获取状态类型
const getStatusType = (status) => {
  const typeMap = {
    '待审批': 'warning',
    '已审批': 'success',
    '已发货': 'primary',
    '已完成': 'success',
    '已取消': 'info'
  }
  return typeMap[status] || 'info'
}

// 获取评级类型
const getRatingType = (rating) => {
  const typeMap = {
    'A': 'success',
    'B': 'primary',
    'C': 'warning',
    'D': 'danger'
  }
  return typeMap[rating] || 'info'
}
</script>

<style scoped lang="scss">
.data-card {
  background: #fff;
  border-radius: 12px;
  padding: 16px;
  margin-top: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);

  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 12px;
    padding-bottom: 12px;
    border-bottom: 1px solid #ebeef5;

    .card-title {
      font-size: 15px;
      font-weight: 600;
      color: #303133;
    }
  }

  .json-preview {
    background: #f5f7fa;
    padding: 12px;
    border-radius: 8px;
    font-size: 12px;
    overflow-x: auto;
    max-height: 300px;
    margin: 0;
  }

  :deep(.el-table) {
    font-size: 13px;
  }
}
</style>
