import { IpcHandler, toPlain } from '../bill/BaseHandler'
import { IpcRequest, IpcResponse, IpcStatus, IpcType } from '@shared/types'
import { getDataSource } from '../../database'
import { TfRecordWorkflow } from '../../entities/TfRecordWorkflow'

export class RecordWorkflowCreateHandler implements IpcHandler {
    readonly operation = IpcType.RECORD_WORKFLOW_CREATE

    async handle(request: IpcRequest): Promise<IpcResponse> {
        try {
            const data = request.payload as Partial<TfRecordWorkflow>
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(TfRecordWorkflow)
            const entity = repo.create(data)
            const saved = await repo.save(entity)
            return { status: IpcStatus.SUCCESS, message: '创建流程类型成功', data: toPlain(saved) }
        } catch (error) {
            return {
                status: IpcStatus.ERROR,
                message: '创建流程类型失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    }
}

export class RecordWorkflowUpdateHandler implements IpcHandler {
    readonly operation = IpcType.RECORD_WORKFLOW_UPDATE

    async handle(request: IpcRequest): Promise<IpcResponse> {
        try {
            const data = request.payload as TfRecordWorkflow
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(TfRecordWorkflow)
            const existing = await repo.findOneBy({ id: data.id })
            if (!existing) {
                return { status: IpcStatus.NOT_FOUND, message: '流程类型不存在' }
            }
            Object.assign(existing, data)
            const saved = await repo.save(existing)
            return { status: IpcStatus.SUCCESS, message: '更新流程类型成功', data: toPlain(saved) }
        } catch (error) {
            return {
                status: IpcStatus.ERROR,
                message: '更新流程类型失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    }
}

export class RecordWorkflowDeleteHandler implements IpcHandler {
    readonly operation = IpcType.RECORD_WORKFLOW_DELETE

    async handle(request: IpcRequest): Promise<IpcResponse> {
        try {
            const { id } = request.payload as { id: number }
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(TfRecordWorkflow)
            const result = await repo.delete(id)
            if (result.affected === 0) {
                return { status: IpcStatus.NOT_FOUND, message: '流程类型不存在' }
            }
            return { status: IpcStatus.SUCCESS, message: '删除流程类型成功' }
        } catch (error) {
            return {
                status: IpcStatus.ERROR,
                message: '删除流程类型失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    }
}

export class RecordWorkflowFindAllHandler implements IpcHandler {
    readonly operation = IpcType.RECORD_WORKFLOW_FIND_ALL

    async handle(): Promise<IpcResponse> {
        try {
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(TfRecordWorkflow)
            const data = await repo.find({ order: { created_at: 'ASC' } })
            return { status: IpcStatus.SUCCESS, message: '查询成功', data: toPlain(data) }
        } catch (error) {
            return {
                status: IpcStatus.ERROR,
                message: '查询失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    }
}
