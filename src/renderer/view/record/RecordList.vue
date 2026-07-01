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

const showAddModal = ref(false)
const addForm = ref<{ workflow_id: number; title: string; description: string }>({
    workflow_id: 0,
    title: '',
    description: ''
})
const selectedWorkflowSegments = ref<SegmentItem[]>([])

const showJumpModal = ref(false)
const jumpRecord = ref<RecordItem | null>(null)
const jumpTargetId = ref<number>(0)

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
        { workflow_id: filterWorkflowId.value, is_archived: 0 },
        (resp: IpcResponse) => {
            records.value = resp.data || []
        }
    )
    loading.value = false
}

const canStepPrev = (item: RecordItem): boolean => {
    const segs = allSegments.value[item.workflow_id] || []
    if (segs.length === 0) return false
    const idx = segs.findIndex((s) => s.id === item.current_segment_id)
    return idx > 0
}

const canStepNext = (item: RecordItem): boolean => {
    const segs = allSegments.value[item.workflow_id] || []
    if (segs.length === 0) return false
    const idx = segs.findIndex((s) => s.id === item.current_segment_id)
    return idx >= 0 && idx < segs.length - 1
}

const handleStepPrev = async (item: RecordItem): Promise<void> => {
    const segs = allSegments.value[item.workflow_id] || []
    const idx = segs.findIndex((s) => s.id === item.current_segment_id)
    if (idx <= 0) return
    await recordIpc.changeStatus(
        { id: item.id, to_segment_id: segs[idx - 1].id },
        async () => {
            Notification.success('状态已更新')
            await loadRecords()
        },
        '状态更新失败'
    )
}

const handleStepNext = async (item: RecordItem): Promise<void> => {
    const segs = allSegments.value[item.workflow_id] || []
    const idx = segs.findIndex((s) => s.id === item.current_segment_id)
    if (idx < 0 || idx >= segs.length - 1) return
    await recordIpc.changeStatus(
        { id: item.id, to_segment_id: segs[idx + 1].id },
        async () => {
            Notification.success('状态已更新')
            await loadRecords()
        },
        '状态更新失败'
    )
}

const openJump = (item: RecordItem): void => {
    jumpRecord.value = item
    jumpTargetId.value = item.current_segment_id
    showJumpModal.value = true
}

const handleJump = async (): Promise<void> => {
    if (!jumpRecord.value || !jumpTargetId.value) return
    await recordIpc.changeStatus(
        { id: jumpRecord.value.id, to_segment_id: jumpTargetId.value },
        async () => {
            Notification.success('状态已跳转')
            showJumpModal.value = false
            await loadRecords()
        },
        '状态跳转失败'
    )
}

const handleArchive = async (item: RecordItem): Promise<void> => {
    await recordIpc.archive(
        { id: item.id },
        async () => {
            Notification.success('归档成功')
            await loadRecords()
        },
        '归档失败'
    )
}

const handleDelete = async (id: number): Promise<void> => {
    await recordIpc.delete(
        { id },
        async () => {
            Notification.success('删除成功')
            await loadRecords()
        },
        '删除失败'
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

const openAdd = (): void => {
    const wfId = filterWorkflowId.value || (workflows.value.length > 0 ? workflows.value[0].id : 0)
    addForm.value = { workflow_id: wfId, title: '', description: '' }
    selectedWorkflowSegments.value = allSegments.value[wfId] || []
    showAddModal.value = true
}

const onWorkflowChange = (wfId: any): void => {
    selectedWorkflowSegments.value = allSegments.value[wfId] || []
}

const handleAdd = async (): Promise<void> => {
    if (!addForm.value.title) {
        Notification.warning({ title: '提示', content: '请填写标题' })
        return
    }
    const segs = selectedWorkflowSegments.value
    const firstSegId = segs.length > 0 ? segs[0].id : 0
    await recordIpc.create(
        { ...addForm.value, current_segment_id: firstSegId },
        async () => {
            Notification.success('创建成功')
            showAddModal.value = false
            await loadRecords()
        },
        '创建失败'
    )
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
    { title: '操作', slotName: 'actions', width: 320, fixed: 'right' as const }
]

onMounted(() => {
    loadWorkflows()
})
</script>

<template>
    <div class="page-container">
        <div class="page-header">
            <h1>📋 流程记录</h1>
            <a-space>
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
                <a-button type="primary" @click="openAdd">新增记录</a-button>
            </a-space>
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
                <a-button
                    type="text"
                    size="mini"
                    :disabled="!canStepPrev(record)"
                    @click="handleStepPrev(record)"
                    >上一步</a-button
                >
                <a-button
                    type="text"
                    size="mini"
                    :disabled="!canStepNext(record)"
                    @click="handleStepNext(record)"
                    >下一步</a-button
                >
                <a-button type="text" size="mini" @click="openJump(record)">跳转</a-button>
                <a-popconfirm content="确认归档?" @ok="handleArchive(record)">
                    <a-button type="text" size="mini">归档</a-button>
                </a-popconfirm>
                <a-button type="text" size="mini" @click="openLog(record)">日志</a-button>
                <a-popconfirm content="确认删除?" @ok="handleDelete(record.id)">
                    <a-button type="text" status="danger" size="mini">删除</a-button>
                </a-popconfirm>
            </template>
        </a-table>

        <a-modal v-model:visible="showAddModal" title="新增记录" @ok="handleAdd">
            <a-form :model="addForm" layout="vertical">
                <a-form-item label="流程类型">
                    <a-select v-model="addForm.workflow_id" allow-clear @change="onWorkflowChange">
                        <a-option v-for="wf in workflows" :key="wf.id" :value="wf.id"
                            >{{ wf.icon }} {{ wf.name }}</a-option
                        >
                    </a-select>
                </a-form-item>
                <a-form-item label="标题">
                    <a-input v-model="addForm.title" placeholder="记录标题" />
                </a-form-item>
                <a-form-item label="备注">
                    <a-textarea v-model="addForm.description" placeholder="备注信息" :rows="3" />
                </a-form-item>
            </a-form>
        </a-modal>

        <a-modal v-model:visible="showJumpModal" title="跳转状态" @ok="handleJump">
            <a-form :model="{ segment_id: jumpTargetId }" layout="vertical">
                <a-form-item label="目标状态">
                    <a-select v-model="jumpTargetId" allow-clear>
                        <a-option
                            v-for="seg in jumpRecord
                                ? allSegments[jumpRecord.workflow_id] || []
                                : []"
                            :key="seg.id"
                            :value="seg.id"
                        >
                            <a-tag :color="seg.color" size="small">{{ seg.name }}</a-tag>
                        </a-option>
                    </a-select>
                </a-form-item>
            </a-form>
        </a-modal>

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
