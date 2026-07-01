<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { accountBalanceIpc } from '@renderer/api/ipc'
import type { IpcResponse } from '@shared/types'
import { Notification } from '@arco-design/web-vue'

interface MonthData {
    date: string
    accounts: { name: string; amount: number }[]
}

const monthData = ref<MonthData[]>([])
const accountNames = ref<string[]>([])
const loading = ref(false)
const showModal = ref(false)
const isEdit = ref(false)

const formDate = ref('')
const formAccounts = ref<Record<string, number>>({})

const filterStart = ref('')
const filterEnd = ref('')

const formModel = computed(() => ({
    date: formDate.value,
    ...formAccounts.value
}))

const filteredData = computed(() => {
    return monthData.value.filter((item) => {
        const m = item.date.slice(0, 7)
        if (filterStart.value && m < filterStart.value) return false
        if (filterEnd.value && m > filterEnd.value) return false
        return true
    })
})

const columns = computed(() => {
    const cols: any[] = [{ title: '日期', dataIndex: 'date', width: 110 }]
    for (const name of accountNames.value) {
        cols.push({ title: name, dataIndex: name, width: 120 })
    }
    cols.push({ title: '合计', dataIndex: '_total', width: 120 })
    cols.push({
        title: '操作',
        slotName: 'actions',
        width: 120,
        fixed: 'right'
    })
    return cols
})

const getRowData = (item: MonthData): Record<string, any> => {
    const row: Record<string, any> = { date: item.date }
    let total = 0
    for (const acc of item.accounts) {
        row[acc.name] = acc.amount
        total += acc.amount
    }
    row._total = total
    return row
}

const tableData = computed(() => filteredData.value.map(getRowData))

const loadData = async (): Promise<void> => {
    loading.value = true
    await accountBalanceIpc.findAll(undefined, (resp: IpcResponse) => {
        monthData.value = resp.data || []
    })
    await loadAccounts()
    loading.value = false
}

const loadAccounts = async (): Promise<void> => {
    await accountBalanceIpc.findAccounts(undefined, (resp: IpcResponse) => {
        accountNames.value = resp.data || []
    })
}

const openAdd = (): void => {
    isEdit.value = false
    formDate.value = ''
    formAccounts.value = {}
    for (const name of accountNames.value) {
        formAccounts.value[name] = 0
    }
    showModal.value = true
}

const openEdit = (item: MonthData): void => {
    isEdit.value = true
    formDate.value = item.date
    formAccounts.value = {}
    for (const acc of item.accounts) {
        formAccounts.value[acc.name] = acc.amount
    }
    showModal.value = true
}

const handleSubmit = async (): Promise<void> => {
    if (!formDate.value) {
        Notification.warning({ title: '请选择月份', content: '月份不能为空' })
        return
    }
    const accounts = Object.entries(formAccounts.value).map(([name, amount]) => ({
        name,
        amount
    }))
    await accountBalanceIpc.save(
        {
            date: String(formDate.value || '') + '-01',
            accounts: accounts.map((a) => ({
                name: String(a.name),
                amount: Number(a.amount)
            }))
        },
        async () => {
            Notification.success('保存成功')
            showModal.value = false
            await loadData()
        },
        '保存失败'
    )
}

const handleDelete = async (date: string): Promise<void> => {
    await accountBalanceIpc.deleteMonth(
        { date },
        async () => {
            Notification.success('删除成功')
            await loadData()
        },
        '删除失败'
    )
}

onMounted(() => {
    loadData()
})
</script>

<template>
    <div class="page-container">
        <div class="page-header">
            <h1>🏦 账户余额</h1>
            <div class="header-actions">
                <a-button type="primary" @click="openAdd">新增月份</a-button>
            </div>
        </div>

        <div class="filter-bar">
            <a-month-picker
                v-model="filterStart"
                placeholder="起始月份"
                style="width: 160px"
                allow-clear
            />
            <a-month-picker
                v-model="filterEnd"
                placeholder="结束月份"
                style="width: 160px"
                allow-clear
            />
        </div>

        <a-table
            :columns="columns"
            :data="tableData"
            :loading="loading"
            :pagination="{ pageSize: 12, showTotal: true }"
            :scroll="{ x: 600 + accountNames.length * 120 }"
            stripe
        >
            <template #actions="{ record }">
                <a-button
                    type="text"
                    size="mini"
                    @click="openEdit(monthData.find((m) => m.date === record.date)!)"
                    >编辑</a-button
                >
                <a-popconfirm content="确认删除该月余额?" @ok="handleDelete(record.date)">
                    <a-button type="text" status="danger" size="mini">删除</a-button>
                </a-popconfirm>
            </template>
        </a-table>

        <a-modal
            v-model:visible="showModal"
            :title="isEdit ? '编辑月度余额' : '新增月度余额'"
            width="600px"
            @ok="handleSubmit"
        >
            <a-form :model="formModel" layout="vertical">
                <a-form-item label="月份">
                    <a-month-picker v-model="formDate" placeholder="选择月份" />
                </a-form-item>
                <a-form-item v-for="name in accountNames" :key="name" :label="name">
                    <a-input-number v-model="formAccounts[name]" :precision="2" />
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
</style>
