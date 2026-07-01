<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { expenseIpc, expenseCategoryIpc } from '@renderer/api/ipc'
import type { IpcResponse } from '@shared/types'
import { Notification } from '@arco-design/web-vue'

interface ExpenseItem {
    id: number
    month_date: string
    date: string
    category: string
    name: string
    amount: number
    remark: string | null
    flag: string | null
    created_at: string
}

interface CategoryItem {
    id: number
    name: string
}

const expenses = ref<ExpenseItem[]>([])
const categories = ref<CategoryItem[]>([])
const loading = ref(false)
const showModal = ref(false)
const isEdit = ref(false)

const filterMonth = ref('')
const filterCategory = ref('')

const form = ref({
    id: 0,
    month_date: '',
    date: '',
    category: '',
    name: '',
    amount: 0,
    remark: '',
    flag: ''
})

const stats = ref({
    byCategory: {} as Record<string, number>,
    total: 0,
    count: 0
})

const loadData = async (): Promise<void> => {
    loading.value = true
    const params: Record<string, any> = {}
    if (filterMonth.value) params.month_date = filterMonth.value + '-01'
    if (filterCategory.value) params.category = filterCategory.value
    await expenseIpc.findAll(
        Object.keys(params).length ? params : undefined,
        (resp: IpcResponse) => {
            expenses.value = resp.data || []
        },
        '查询失败'
    )
    loading.value = false
}

const loadCategories = async (): Promise<void> => {
    await expenseCategoryIpc.findAll(undefined, (resp: IpcResponse) => {
        categories.value = resp.data || []
    })
}

const loadStats = async (): Promise<void> => {
    const params = filterMonth.value ? { month_date: filterMonth.value + '-01' } : undefined
    await expenseIpc.statistics(params, (resp: IpcResponse) => {
        stats.value = resp.data || { byCategory: {}, total: 0, count: 0 }
    })
}

const onFilterChange = (): void => {
    loadData()
    loadStats()
}

const openAdd = (): void => {
    isEdit.value = false
    const now = new Date()
    const y = now.getFullYear()
    const m = String(now.getMonth() + 1).padStart(2, '0')
    const d = String(now.getDate()).padStart(2, '0')
    form.value = {
        id: 0,
        month_date: filterMonth.value || `${y}-${m}`,
        date: `${y}-${m}-${d}`,
        category: '',
        name: '',
        amount: 0,
        remark: '',
        flag: ''
    }
    showModal.value = true
}

const openEdit = (item: ExpenseItem): void => {
    isEdit.value = true
    form.value = {
        id: item.id,
        month_date: item.month_date ? item.month_date.slice(0, 7) : '',
        date: item.date ? item.date.slice(0, 10) : '',
        category: item.category,
        name: item.name,
        amount: item.amount,
        remark: item.remark || '',
        flag: item.flag || ''
    }
    showModal.value = true
}

const handleSubmit = async (): Promise<void> => {
    if (!form.value.name || !form.value.category) {
        Notification.warning({
            title: '请填写必要字段',
            content: '名称和类别不能为空'
        })
        return
    }
    const payload = {
        id: form.value.id,
        month_date: String(form.value.month_date || '') + '-01',
        date: String(form.value.date || ''),
        category: String(form.value.category || ''),
        name: String(form.value.name || ''),
        amount: Number(form.value.amount) || 0,
        remark: String(form.value.remark || ''),
        flag: String(form.value.flag || '')
    }

    if (isEdit.value) {
        await expenseIpc.update(
            payload,
            async () => {
                Notification.success('更新成功')
                showModal.value = false
                await loadData()
                await loadStats()
            },
            '更新失败'
        )
    } else {
        const { id, ...rest } = payload
        await expenseIpc.create(
            rest,
            async () => {
                Notification.success('创建成功')
                showModal.value = false
                await loadData()
                await loadStats()
            },
            '创建失败'
        )
    }
}

const handleDelete = async (id: number): Promise<void> => {
    await expenseIpc.delete(
        { id },
        async () => {
            Notification.success('删除成功')
            await loadData()
            await loadStats()
        },
        '删除失败'
    )
}

const handleImport = async (): Promise<void> => {
    const filePath = await window.api.selectExcel()
    if (!filePath) return
    await expenseIpc.importExcel(
        { filePath },
        async (resp: IpcResponse) => {
            Notification.success(resp.message)
            await loadData()
            await loadCategories()
            await loadStats()
        },
        '导入失败'
    )
}

const formatMoney = (val: number): string => {
    return val.toLocaleString('zh-CN', {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    })
}

const columns = [
    { title: '日期', dataIndex: 'date', width: 120 },
    { title: '类别', dataIndex: 'category', width: 80 },
    { title: '名称', dataIndex: 'name', width: 150 },
    { title: '金额', dataIndex: 'amount', width: 100, slotName: 'amount' },
    { title: '备注', dataIndex: 'remark', width: 150 },
    { title: '标记', dataIndex: 'flag', width: 100 },
    { title: '操作', slotName: 'actions', width: 120, fixed: 'right' as const }
]

onMounted(() => {
    loadData()
    loadCategories()
    loadStats()
})
</script>

<template>
    <div class="page-container">
        <div class="page-header">
            <h1>💰 消费记录</h1>
            <div class="header-actions">
                <a-button type="primary" @click="openAdd">新增</a-button>
                <a-button @click="handleImport">导入 Excel</a-button>
            </div>
        </div>

        <div class="filter-bar">
            <a-month-picker
                v-model="filterMonth"
                placeholder="选择月份"
                style="width: 160px"
                allow-clear
                @change="onFilterChange"
            />
            <a-select
                v-model="filterCategory"
                placeholder="类别筛选"
                style="width: 140px"
                allow-clear
                @change="onFilterChange"
            >
                <a-option v-for="c in categories" :key="c.name" :value="c.name">{{
                    c.name
                }}</a-option>
            </a-select>
        </div>

        <div v-if="stats.total > 0" class="stats-bar">
            <div class="stat-card">
                <div class="stat-label">总计</div>
                <div class="stat-value">¥{{ formatMoney(stats.total) }}</div>
            </div>
            <div v-for="(amount, cat) in stats.byCategory" :key="cat" class="stat-card">
                <div class="stat-label">{{ cat }}</div>
                <div class="stat-value">¥{{ formatMoney(amount) }}</div>
            </div>
        </div>

        <a-table
            :columns="columns"
            :data="expenses"
            :loading="loading"
            :pagination="{ pageSize: 20, showTotal: true }"
            :scroll="{ x: 800 }"
            stripe
        >
            <template #amount="{ record }">
                <span :class="record.amount > 0 ? 'amount-out' : 'amount-in'">
                    ¥{{ formatMoney(record.amount) }}
                </span>
            </template>
            <template #actions="{ record }">
                <a-button type="text" size="mini" @click="openEdit(record)">编辑</a-button>
                <a-popconfirm content="确认删除?" @ok="handleDelete(record.id)">
                    <a-button type="text" status="danger" size="mini">删除</a-button>
                </a-popconfirm>
            </template>
        </a-table>

        <a-modal
            v-model:visible="showModal"
            :title="isEdit ? '编辑消费记录' : '新增消费记录'"
            @ok="handleSubmit"
        >
            <a-form :model="form" layout="vertical">
                <a-form-item label="月份">
                    <a-month-picker v-model="form.month_date" placeholder="选择月份" />
                </a-form-item>
                <a-form-item label="日期">
                    <a-date-picker v-model="form.date" placeholder="选择日期" />
                </a-form-item>
                <a-form-item label="类别">
                    <a-select v-model="form.category" placeholder="选择类别">
                        <a-option v-for="c in categories" :key="c.name" :value="c.name">{{
                            c.name
                        }}</a-option>
                    </a-select>
                </a-form-item>
                <a-form-item label="名称">
                    <a-input v-model="form.name" placeholder="消费名称" />
                </a-form-item>
                <a-form-item label="金额">
                    <a-input-number v-model="form.amount" :precision="2" />
                </a-form-item>
                <a-form-item label="备注">
                    <a-input v-model="form.remark" placeholder="备注（可选）" />
                </a-form-item>
                <a-form-item label="标记">
                    <a-input v-model="form.flag" placeholder="标记（可选）" />
                </a-form-item>
            </a-form>
        </a-modal>
    </div>
</template>

<style scoped>
.page-container {
    padding: 20px;
    max-width: 1200px;
    margin: 0 auto;
}
.page-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
}
.page-header h1 {
    margin: 0;
    font-size: 1.5rem;
}
.header-actions {
    display: flex;
    gap: 8px;
}
.filter-bar {
    display: flex;
    gap: 12px;
    margin-bottom: 16px;
}
.stats-bar {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    margin-bottom: 16px;
}
.stat-card {
    background: rgba(255, 255, 255, 0.1);
    padding: 12px 16px;
    border-radius: 8px;
    min-width: 100px;
}
.stat-label {
    font-size: 12px;
    opacity: 0.7;
}
.stat-value {
    font-size: 16px;
    font-weight: bold;
}
.amount-out {
    color: #f53f3f;
}
.amount-in {
    color: #00b42a;
}
</style>
