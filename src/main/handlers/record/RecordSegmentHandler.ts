import { IpcHandler, toPlain } from '../bill/BaseHandler'
import { IpcRequest, IpcResponse, IpcStatus, IpcType } from '@shared/types'
import { getDataSource } from '../../database'
import { TfRecordWorkflowSegment } from '../../entities/TfRecordWorkflowSegment'

export class RecordSegmentCreateHandler implements IpcHandler {
    readonly operation = IpcType.RECORD_SEGMENT_CREATE

    async handle(request: IpcRequest): Promise<IpcResponse> {
        try {
            const data = request.payload as Partial<TfRecordWorkflowSegment>
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(TfRecordWorkflowSegment)
            const entity = repo.create(data)
            const saved = await repo.save(entity)
            return { status: IpcStatus.SUCCESS, message: '创建状态段成功', data: toPlain(saved) }
        } catch (error) {
            return {
                status: IpcStatus.ERROR,
                message: '创建状态段失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    }
}

export class RecordSegmentUpdateHandler implements IpcHandler {
    readonly operation = IpcType.RECORD_SEGMENT_UPDATE

    async handle(request: IpcRequest): Promise<IpcResponse> {
        try {
            const data = request.payload as TfRecordWorkflowSegment
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(TfRecordWorkflowSegment)
            const existing = await repo.findOneBy({ id: data.id })
            if (!existing) {
                return { status: IpcStatus.NOT_FOUND, message: '状态段不存在' }
            }
            Object.assign(existing, data)
            const saved = await repo.save(existing)
            return { status: IpcStatus.SUCCESS, message: '更新状态段成功', data: toPlain(saved) }
        } catch (error) {
            return {
                status: IpcStatus.ERROR,
                message: '更新状态段失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    }
}

export class RecordSegmentDeleteHandler implements IpcHandler {
    readonly operation = IpcType.RECORD_SEGMENT_DELETE

    async handle(request: IpcRequest): Promise<IpcResponse> {
        try {
            const { id } = request.payload as { id: number }
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(TfRecordWorkflowSegment)
            const result = await repo.delete(id)
            if (result.affected === 0) {
                return { status: IpcStatus.NOT_FOUND, message: '状态段不存在' }
            }
            return { status: IpcStatus.SUCCESS, message: '删除状态段成功' }
        } catch (error) {
            return {
                status: IpcStatus.ERROR,
                message: '删除状态段失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    }
}

export class RecordSegmentFindByWorkflowHandler implements IpcHandler {
    readonly operation = IpcType.RECORD_SEGMENT_FIND_BY_WORKFLOW

    async handle(request: IpcRequest): Promise<IpcResponse> {
        try {
            const { workflow_id } = request.payload as { workflow_id: number }
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(TfRecordWorkflowSegment)
            const data = await repo.find({
                where: { workflow_id },
                order: { sort_order: 'ASC' }
            })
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
