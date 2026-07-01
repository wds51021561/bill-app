<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { accountIpc, dataClearAll } from '@renderer/api/ipc'
import type { IpcResponse } from '@shared/types'
import { Notification } from '@arco-design/web-vue'

interface AccountItem {
    id: number
    name: string
    sort_order: number
    created_at: string
}

const accounts = ref<AccountItem[]>([])
const loading = ref(false)
const showModal = ref(false)
const newName = ref('')

const loadData = async (): Promise<void> => {
    loading.value = true
    await accountIpc.findAll(undefined, (resp: IpcResponse) => {
        accounts.value = resp.data || []
    })
    loading.value = false
}

const handleAdd = async (): Promise<void> => {
    if (!newName.value.trim()) {
        Notification.warning({
            title: '请输入账户名称',
            content: '账户名称不能为空'
        })
        return
    }
    await accountIpc.create(
        { name: newName.value.trim(), sort_order: accounts.value.length },
        async () => {
            Notification.success('创建成功')
            showModal.value = false
            newName.value = ''
            await loadData()
        },
        '创建失败'
    )
}

const handleDelete = async (id: number): Promise<void> => {
    await accountIpc.delete(
        { id },
        async () => {
            Notification.success('删除成功')
            await loadData()
        },
        '删除失败'
    )
}

const handleClearAll = async (): Promise<void> => {
    await dataClearAll(
        undefined,
        async (resp: IpcResponse) => {
            Notification.success(resp.message)
            await loadData()
        },
        '清空失败'
    )
}

const columns = [
    { title: 'ID', dataIndex: 'id', width: 60 },
    { title: '账户名称', dataIndex: 'name', width: 200 },
    { title: '排序', dataIndex: 'sort_order', width: 80 },
    { title: '操作', slotName: 'actions', width: 100 }
]

onMounted(() => {
    loadData()
})
</script>

<template>
    <div class="page-container">
        <div class="page-header">
            <h1>🏦 账户管理</h1>
            <a-button type="primary" @click="showModal = true">新增账户</a-button>
            <a-popconfirm
                content="确认清空所有记账数据？（消费记录、余额、账户、类别、资产）"
                @ok="handleClearAll"
            >
                <a-button status="danger">清空数据</a-button>
            </a-popconfirm>
        </div>

        <a-table :columns="columns" :data="accounts" :loading="loading" stripe>
            <template #actions="{ record }">
                <a-popconfirm content="确认删除该账户?" @ok="handleDelete(record.id)">
                    <a-button type="text" status="danger" size="mini">删除</a-button>
                </a-popconfirm>
            </template>
        </a-table>

        <a-modal v-model:visible="showModal" title="新增账户" @ok="handleAdd">
            <a-form :model="{}" layout="vertical">
                <a-form-item label="账户名称">
                    <a-input v-model="newName" placeholder="如：支付宝、微信、工行" />
                </a-form-item>
            </a-form>
        </a-modal>
    </div>
</template>

<style scoped>
.page-container {
    padding: 20px;
    max-width: 800px;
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
</style>
