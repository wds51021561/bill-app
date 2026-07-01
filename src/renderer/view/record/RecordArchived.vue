<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { recordWorkflowIpc, recordSegmentIpc, recordIpc, recordLogIpc } from '@renderer/api/ipc'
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

interface RecordItem {
    id: number
    workflow_id: number
    title: string
    description: string | null
    current_segment_id: number
    is_archived: number
    created_at: string
    updated_at: string
    current_segment: SegmentItem | null
}

interface LogItem {
    id: number
    record_id: number
    from_segment_id: number | null
    to_segment_id: number
    note: string | null
    created_at: string
    from_segment: SegmentItem | null
    to_segment: SegmentItem | null
}

const workflows = ref<WorkflowItem[]>([])
const allSegments = ref<Record<number, SegmentItem[]>>({})
const records = ref<RecordItem[]>([])
const loading = ref(false)
const filterWorkflowId = ref<number | undefined>(undefined)

const showLogModal = ref(false)
const logRecord = ref<RecordItem | null>(null)
const logs = ref<LogItem[]>([])
const logLoading = ref(false)

const loadWorkflows = async (): Promise<void> => {
    await recordWorkflowIpc.findAll(undefined, (resp: IpcResponse) => {
        workflows.value = resp.data || []
    })
    for (const wf of workflows.value) {
        await recordSegmentIpc.findByWorkflow({ workflow_id: wf.id }, (resp: IpcResponse) => {
            allSegments.value[wf.id] = resp.data || []
        })
    }
    if (workflows.value.length > 0 && !filterWorkflowId.value) {
        filterWorkflowId.value = workflows.value[0].id
    }
    await loadRecords()
}

const loadRecords = async (): Promise<void> => {
    loading.value = true
    await recordIpc.findAll(
        { workflow_id: filterWorkflowId.value, is_archived: 1 },
        (resp: IpcResponse) => {
            records.value = resp.data || []
        }
    )
    loading.value = false
}

const handleUnarchive = async (item: RecordItem): Promise<void> => {
    await recordIpc.unarchive(
        { id: item.id },
        async () => {
            Notification.success('取消归档成功')
            await loadRecords()
        },
        '取消归档失败'
    )
}

const openLog = async (item: RecordItem): Promise<void> => {
    logRecord.value = item
    showLogModal.value = true
    logLoading.value = true
    await recordLogIpc.findByRecord({ record_id: item.id }, (resp: IpcResponse) => {
        logs.value = resp.data || []
    })
    logLoading.value = false
}

const getWorkflow = (id: number): WorkflowItem | undefined =>
    workflows.value.find((w) => w.id === id)

const formatDateTime = (val: string): string => {
    const d = new Date(val)
    const y = d.getFullYear()
    const M = String(d.getMonth() + 1).padStart(2, '0')
    const D = String(d.getDate()).padStart(2, '0')
    const h = String(d.getHours()).padStart(2, '0')
    const m = String(d.getMinutes()).padStart(2, '0')
    return `${y}/${M}/${D} ${h}:${m}`
}

const columns = [
    { title: '流程类型', slotName: 'workflow', width: 130 },
    { title: '标题', dataIndex: 'title', width: 200 },
    { title: '当前状态', slotName: 'status', width: 100 },
    { title: '更新时间', dataIndex: 'updated_at', width: 160, slotName: 'updated_at' },
    { title: '操作', slotName: 'actions', width: 180, fixed: 'right' as const }
]

onMounted(() => {
    loadWorkflows()
})
</script>

<template>
    <div class="page-container">
        <div class="page-header">
            <h1>📦 归档记录</h1>
            <a-select
                v-model="filterWorkflowId"
                style="width: 160px"
                placeholder="选择流程"
                allow-clear
                @change="loadRecords"
            >
                <a-option v-for="wf in workflows" :key="wf.id" :value="wf.id"
                    >{{ wf.icon }} {{ wf.name }}</a-option
                >
            </a-select>
        </div>

        <a-table
            :columns="columns"
            :data="records"
            :loading="loading"
            :pagination="{ pageSize: 20, showTotal: true }"
            stripe
        >
            <template #workflow="{ record }">
                <span v-if="getWorkflow(record.workflow_id)"
                    >{{ getWorkflow(record.workflow_id)?.icon }}
                    {{ getWorkflow(record.workflow_id)?.name }}</span
                >
                <span v-else style="color: #999">-</span>
            </template>
            <template #status="{ record }">
                <a-tag v-if="record.current_segment" :color="record.current_segment.color">{{
                    record.current_segment.name
                }}</a-tag>
                <a-tag v-else color="gray">未知</a-tag>
            </template>
            <template #updated_at="{ record }">
                {{ formatDateTime(record.updated_at) }}
            </template>
            <template #actions="{ record }">
                <a-button type="text" size="mini" @click="handleUnarchive(record)"
                    >取消归档</a-button
                >
                <a-button type="text" size="mini" @click="openLog(record)">日志</a-button>
            </template>
        </a-table>

        <a-modal
            v-model:visible="showLogModal"
            :title="`状态日志 - ${logRecord?.title}`"
            width="700px"
            :footer="false"
        >
            <a-table
                :columns="[
                    { title: '时间', dataIndex: 'created_at', width: 160, slotName: 'time' },
                    { title: '从', slotName: 'from', width: 100 },
                    { title: '到', slotName: 'to', width: 100 },
                    { title: '备注', dataIndex: 'note', ellipsis: true }
                ]"
                :data="logs"
                :loading="logLoading"
                stripe
                :pagination="false"
            >
                <template #time="{ record }">
                    {{ formatDateTime(record.created_at) }}
                </template>
                <template #from="{ record }">
                    <a-tag
                        v-if="record.from_segment"
                        :color="record.from_segment.color"
                        size="small"
                        >{{ record.from_segment.name }}</a-tag
                    >
                    <span v-else style="color: #999">-</span>
                </template>
                <template #to="{ record }">
                    <a-tag v-if="record.to_segment" :color="record.to_segment.color" size="small">{{
                        record.to_segment.name
                    }}</a-tag>
                    <span v-else style="color: #999">-</span>
                </template>
            </a-table>
        </a-modal>
    </div>
</template>
