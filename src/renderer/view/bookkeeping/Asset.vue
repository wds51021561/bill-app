<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { assetIpc } from '@renderer/api/ipc'
import type { IpcResponse } from '@shared/types'
import { Notification } from '@arco-design/web-vue'

interface AssetItem {
    id: number
    name: string
    category: string
    price: number
    status: string
    created_at: string
}

const assets = ref<AssetItem[]>([])
const loading = ref(false)
const showModal = ref(false)
const isEdit = ref(false)
const filterStatus = ref('')

const form = ref({
    id: 0,
    name: '',
    category: '',
    price: 0,
    status: '在用'
})

const statusOptions = ['在用', '废弃', '损坏', '丢失', '送人', '出售']

const loadData = async (): Promise<void> => {
    loading.value = true
    await assetIpc.findAll(undefined, (resp: IpcResponse) => {
        let data = resp.data || []
        if (filterStatus.value) {
            data = data.filter((a: AssetItem) => a.status === filterStatus.value)
        }
        assets.value = data
    })
    loading.value = false
}

const openAdd = (): void => {
    isEdit.value = false
    form.value = { id: 0, name: '', category: '', price: 0, status: '在用' }
    showModal.value = true
}

const openEdit = (item: AssetItem): void => {
    isEdit.value = true
    form.value = {
        id: item.id,
        name: item.name,
        category: item.category,
        price: item.price,
        status: item.status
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
    if (isEdit.value) {
        await assetIpc.update(
            form.value,
            async () => {
                Notification.success('更新成功')
                showModal.value = false
                await loadData()
            },
            '更新失败'
        )
    } else {
        const { id, ...rest } = form.value
        await assetIpc.create(
            rest,
            async () => {
                Notification.success('创建成功')
                showModal.value = false
                await loadData()
            },
            '创建失败'
        )
    }
}

const handleDelete = async (id: number): Promise<void> => {
    await assetIpc.delete(
        { id },
        async () => {
            Notification.success('删除成功')
            await loadData()
        },
        '删除失败'
    )
}

const formatMoney = (val: number): string => {
    return '¥' + val.toLocaleString('zh-CN', { minimumFractionDigits: 0 })
}

const columns = [
    { title: '名称', dataIndex: 'name', width: 150 },
    { title: '类别', dataIndex: 'category', width: 120 },
    { title: '价格', dataIndex: 'price', width: 100, slotName: 'price' },
    { title: '状态', dataIndex: 'status', width: 80, slotName: 'status' },
    { title: '操作', slotName: 'actions', width: 120, fixed: 'right' as const }
]

onMounted(() => {
    loadData()
})
</script>

<template>
    <div class="page-container">
        <div class="page-header">
            <h1>📱 数码资产</h1>
            <a-button type="primary" @click="openAdd">新增资产</a-button>
        </div>

        <div class="filter-bar">
            <a-select
                v-model="filterStatus"
                placeholder="状态筛选"
                style="width: 140px"
                allow-clear
                @change="loadData"
            >
                <a-option v-for="s in statusOptions" :key="s" :value="s">{{ s }}</a-option>
            </a-select>
        </div>

        <a-table
            :columns="columns"
            :data="assets"
            :loading="loading"
            :pagination="{ pageSize: 20, showTotal: true }"
            stripe
        >
            <template #price="{ record }">
                {{ formatMoney(record.price) }}
            </template>
            <template #status="{ record }">
                <a-tag
                    :color="
                        record.status === '在用'
                            ? 'green'
                            : record.status === '损坏'
                              ? 'red'
                              : 'gray'
                    "
                >
                    {{ record.status }}
                </a-tag>
            </template>
            <template #actions="{ record }">
                <a-button type="text" size="mini" @click="openEdit(record)">编辑</a-button>
                <a-popconfirm content="确认删除该资产?" @ok="handleDelete(record.id)">
                    <a-button type="text" status="danger" size="mini">删除</a-button>
                </a-popconfirm>
            </template>
        </a-table>

        <a-modal
            v-model:visible="showModal"
            :title="isEdit ? '编辑资产' : '新增资产'"
            @ok="handleSubmit"
        >
            <a-form :model="form" layout="vertical">
                <a-form-item label="名称">
                    <a-input v-model="form.name" placeholder="资产名称" />
                </a-form-item>
                <a-form-item label="类别">
                    <a-input v-model="form.category" placeholder="类别" />
                </a-form-item>
                <a-form-item label="价格">
                    <a-input-number v-model="form.price" :precision="0" />
                </a-form-item>
                <a-form-item label="状态">
                    <a-select v-model="form.status">
                        <a-option v-for="s in statusOptions" :key="s" :value="s">{{ s }}</a-option>
                    </a-select>
                </a-form-item>
            </a-form>
        </a-modal>
    </div>
</template>

<style scoped>
.page-container {
    padding: 20px;
    max-width: 1000px;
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
.filter-bar {
    margin-bottom: 16px;
}
</style>
