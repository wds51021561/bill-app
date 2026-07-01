<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { recordWorkflowIpc, recordSegmentIpc } from '@renderer/api/ipc'
import type { IpcResponse } from '@shared/types'
import { Notification } from '@arco-design/web-vue'

interface WorkflowItem {
    id: number
    name: string
    icon: string
    created_at: string
}

interface SegmentItem {
    id: number
    workflow_id: number
    name: string
    sort_order: number
    color: string
    created_at: string
}

const workflows = ref<WorkflowItem[]>([])
const loading = ref(false)

const showWfModal = ref(false)
const editingWf = ref(false)
const wfForm = ref<{ id?: number; name: string; icon: string }>({ name: '', icon: '' })

const showSegmentModal = ref(false)
const currentWorkflow = ref<WorkflowItem | null>(null)
const segments = ref<SegmentItem[]>([])
const segmentLoading = ref(false)
const segmentForm = ref<{ id: number; name: string; color: string }>({
    id: 0,
    name: '',
    color: '#1890ff'
})
const editingSegment = ref(false)

const formatDateTime = (val: string): string => {
    const d = new Date(val)
    const y = d.getFullYear()
    const M = String(d.getMonth() + 1).padStart(2, '0')
    const D = String(d.getDate()).padStart(2, '0')
    const h = String(d.getHours()).padStart(2, '0')
    const m = String(d.getMinutes()).padStart(2, '0')
    return `${y}/${M}/${D} ${h}:${m}`
}

const loadWorkflows = async (): Promise<void> => {
    loading.value = true
    await recordWorkflowIpc.findAll(undefined, (resp: IpcResponse) => {
        workflows.value = resp.data || []
    })
    loading.value = false
}

const commonIcons = [
    '📋',
    '📝',
    '✅',
    '🔄',
    '📊',
    '📁',
    '📄',
    '🔍',
    '📌',
    '🚀',
    '⭐',
    '💡',
    '🏗️',
    '🔧',
    '📎',
    '📨',
    '📤',
    '🔔',
    '🗂️',
    '🏁',
    '⏳',
    '🎯',
    '📅',
    '🔐',
    '👤',
    '👥',
    '📈',
    '💰',
    '🛡️',
    '🔗',
    '📦',
    '🖊️',
    '✉️',
    '❤️',
    '💎',
    '🎨',
    '🌐',
    '⚡',
    '🎉',
    '🔖'
]

const openAddWf = (): void => {
    editingWf.value = false
    wfForm.value = { name: '', icon: '📋' }
    showWfModal.value = true
}

const openEditWf = (item: WorkflowItem): void => {
    editingWf.value = true
    wfForm.value = { id: item.id, name: item.name, icon: item.icon }
    showWfModal.value = true
}

const handleSaveWf = async (): Promise<void> => {
    if (!wfForm.value.name) {
        Notification.warning({ title: '提示', content: '请填写名称' })
        return
    }
    if (editingWf.value) {
        await recordWorkflowIpc.update(
            wfForm.value,
            async () => {
                Notification.success('更新成功')
                showWfModal.value = false
                await loadWorkflows()
            },
            '更新失败'
        )
    } else {
        await recordWorkflowIpc.create(
            wfForm.value,
            async () => {
                Notification.success('创建成功')
                showWfModal.value = false
                await loadWorkflows()
            },
            '创建失败'
        )
    }
}

const handleDeleteWf = async (id: number): Promise<void> => {
    await recordWorkflowIpc.delete(
        { id },
        async () => {
            Notification.success('删除成功')
            await loadWorkflows()
        },
        '删除失败'
    )
}

const openSegmentManager = async (wf: WorkflowItem): Promise<void> => {
    currentWorkflow.value = wf
    showSegmentModal.value = true
    await loadSegments(wf.id)
}

const loadSegments = async (workflow_id: number): Promise<void> => {
    segmentLoading.value = true
    await recordSegmentIpc.findByWorkflow({ workflow_id }, (resp: IpcResponse) => {
        segments.value = resp.data || []
    })
    segmentLoading.value = false
}

const openEditSegment = (item: SegmentItem): void => {
    editingSegment.value = true
    segmentForm.value = { id: item.id, name: item.name, color: item.color }
}

const handleSaveSegment = async (): Promise<void> => {
    if (!segmentForm.value.name || !currentWorkflow.value) {
        Notification.warning({ title: '提示', content: '请填写名称' })
        return
    }
    if (editingSegment.value) {
        await recordSegmentIpc.update(
            segmentForm.value,
            async () => {
                Notification.success('更新成功')
                await loadSegments(currentWorkflow.value!.id)
            },
            '更新失败'
        )
    } else {
        await recordSegmentIpc.create(
            {
                workflow_id: currentWorkflow.value.id,
                name: segmentForm.value.name,
                color: segmentForm.value.color,
                sort_order: segments.value.length
            },
            async () => {
                Notification.success('创建成功')
                await loadSegments(currentWorkflow.value!.id)
            },
            '创建失败'
        )
    }
}

const handleDeleteSegment = async (id: number): Promise<void> => {
    await recordSegmentIpc.delete(
        { id },
        async () => {
            Notification.success('删除成功')
            if (currentWorkflow.value) await loadSegments(currentWorkflow.value.id)
        },
        '删除失败'
    )
}

const moveSegment = async (index: number, direction: -1 | 1): Promise<void> => {
    const target = index + direction
    if (target < 0 || target >= segments.value.length) return
    const items = [...segments.value]
    ;[items[index], items[target]] = [items[target], items[index]]
    for (let i = 0; i < items.length; i++) {
        items[i].sort_order = i
    }
    await recordSegmentIpc.update(
        { id: items[index].id, sort_order: items[index].sort_order },
        async () => {
            if (currentWorkflow.value) await loadSegments(currentWorkflow.value.id)
        }
    )
}

const wfColumns = [
    { title: '名称', dataIndex: 'name', width: 150 },
    { title: '图标', dataIndex: 'icon', width: 80, slotName: 'icon' },
    { title: '创建时间', slotName: 'created_at', width: 180 },
    { title: '操作', slotName: 'actions', width: 220, fixed: 'right' as const }
]

const segmentColumns = [
    { title: '排序', dataIndex: 'sort_order', width: 60 },
    { title: '名称', dataIndex: 'name', width: 120 },
    { title: '颜色', dataIndex: 'color', width: 80, slotName: 'color' },
    { title: '操作', slotName: 'actions', width: 200 }
]

onMounted(() => {
    loadWorkflows()
})
</script>

<template>
    <div class="page-container">
        <div class="page-header">
            <h1>⚙️ 流程配置</h1>
            <a-button type="primary" @click="openAddWf">新增流程</a-button>
        </div>

        <a-table :columns="wfColumns" :data="workflows" :loading="loading" stripe>
            <template #icon="{ record }">
                <span style="font-size: 20px">{{ record.icon }}</span>
            </template>
            <template #created_at="{ record }">
                {{ formatDateTime(record.created_at) }}
            </template>
            <template #actions="{ record }">
                <a-button type="text" size="mini" @click="openSegmentManager(record)"
                    >管理状态</a-button
                >
                <a-button type="text" size="mini" @click="openEditWf(record)">编辑</a-button>
                <a-popconfirm content="确认删除该流程类型?" @ok="handleDeleteWf(record.id)">
                    <a-button type="text" status="danger" size="mini">删除</a-button>
                </a-popconfirm>
            </template>
        </a-table>

        <a-modal
            v-model:visible="showWfModal"
            :title="editingWf ? '编辑流程' : '新增流程'"
            @ok="handleSaveWf"
        >
            <a-form :model="wfForm" layout="vertical">
                <a-form-item label="名称">
                    <a-input v-model="wfForm.name" placeholder="流程名称" />
                </a-form-item>
                <a-form-item label="图标">
                    <div class="icon-grid">
                        <div
                            v-for="ico in commonIcons"
                            :key="ico"
                            class="icon-item"
                            :class="{ selected: wfForm.icon === ico }"
                            @click="wfForm.icon = ico"
                        >
                            {{ ico }}
                        </div>
                    </div>
                </a-form-item>
            </a-form>
        </a-modal>

        <a-modal
            v-model:visible="showSegmentModal"
            :title="`管理状态 - ${currentWorkflow?.name}`"
            width="600px"
            :footer="false"
        >
            <div style="margin-bottom: 16px">
                <a-space>
                    <a-input
                        v-model="segmentForm.name"
                        placeholder="状态名称"
                        style="width: 160px"
                    />
                    <input
                        v-model="segmentForm.color"
                        type="color"
                        style="
                            height: 32px;
                            width: 50px;
                            padding: 0;
                            border: 1px solid #ddd;
                            cursor: pointer;
                        "
                    />
                    <a-button type="primary" @click="handleSaveSegment">{{
                        editingSegment ? '更新' : '添加'
                    }}</a-button>
                </a-space>
            </div>

            <a-table
                :columns="segmentColumns"
                :data="segments"
                :loading="segmentLoading"
                stripe
                :pagination="false"
            >
                <template #color="{ record }">
                    <a-tag :color="record.color">{{ record.color }}</a-tag>
                </template>
                <template #actions="{ record, rowIndex }">
                    <a-button
                        type="text"
                        size="mini"
                        :disabled="rowIndex === 0"
                        @click="moveSegment(rowIndex, -1)"
                        >↑</a-button
                    >
                    <a-button
                        type="text"
                        size="mini"
                        :disabled="rowIndex === segments.length - 1"
                        @click="moveSegment(rowIndex, 1)"
                        >↓</a-button
                    >
                    <a-button type="text" size="mini" @click="openEditSegment(record)"
                        >编辑</a-button
                    >
                    <a-popconfirm content="确认删除?" @ok="handleDeleteSegment(record.id)">
                        <a-button type="text" status="danger" size="mini">删除</a-button>
                    </a-popconfirm>
                </template>
            </a-table>
        </a-modal>
    </div>
</template>

<style scoped>
.icon-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(52px, 1fr));
    gap: 6px;
    width: 100%;
}

.icon-item {
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 22px;
    padding: 6px 0;
    border: 2px solid transparent;
    border-radius: 6px;
    cursor: pointer;
    transition: all 0.2s;
}

.icon-item:hover {
    background: var(--color-fill-2);
}

.icon-item.selected {
    border-color: var(--color-primary);
    background: var(--color-primary-light-1);
}
</style>
