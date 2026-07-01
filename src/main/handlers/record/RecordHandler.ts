import { IpcHandler, toPlain } from '../bill/BaseHandler'
import { IpcRequest, IpcResponse, IpcStatus, IpcType } from '@shared/types'
import { getDataSource } from '../../database'
import { TfRecord } from '../../entities/TfRecord'
import { TfRecordLog } from '../../entities/TfRecordLog'
import { TfRecordWorkflowSegment } from '../../entities/TfRecordWorkflowSegment'
import { In } from 'typeorm'

export class RecordCreateHandler implements IpcHandler {
    readonly operation = IpcType.RECORD_CREATE

    async handle(request: IpcRequest): Promise<IpcResponse> {
        try {
            const data = request.payload as Partial<TfRecord>
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(TfRecord)
            const entity = repo.create({
                ...data,
                current_segment_id: data.current_segment_id || 0,
                is_archived: 0,
                updated_at: new Date()
            })
            const saved = await repo.save(entity)
            return { status: IpcStatus.SUCCESS, message: '创建记录成功', data: toPlain(saved) }
        } catch (error) {
            return {
                status: IpcStatus.ERROR,
                message: '创建记录失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    }
}

export class RecordUpdateHandler implements IpcHandler {
    readonly operation = IpcType.RECORD_UPDATE

    async handle(request: IpcRequest): Promise<IpcResponse> {
        try {
            const data = request.payload as TfRecord
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(TfRecord)
            const existing = await repo.findOneBy({ id: data.id })
            if (!existing) {
                return { status: IpcStatus.NOT_FOUND, message: '记录不存在' }
            }
            Object.assign(existing, data, { updated_at: new Date() })
            const saved = await repo.save(existing)
            return { status: IpcStatus.SUCCESS, message: '更新记录成功', data: toPlain(saved) }
        } catch (error) {
            return {
                status: IpcStatus.ERROR,
                message: '更新记录失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    }
}

export class RecordDeleteHandler implements IpcHandler {
    readonly operation = IpcType.RECORD_DELETE

    async handle(request: IpcRequest): Promise<IpcResponse> {
        try {
            const { id } = request.payload as { id: number }
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(TfRecord)
            const result = await repo.delete(id)
            if (result.affected === 0) {
                return { status: IpcStatus.NOT_FOUND, message: '记录不存在' }
            }
            return { status: IpcStatus.SUCCESS, message: '删除记录成功' }
        } catch (error) {
            return {
                status: IpcStatus.ERROR,
                message: '删除记录失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    }
}

export class RecordFindAllHandler implements IpcHandler {
    readonly operation = IpcType.RECORD_FIND_ALL

    async handle(request: IpcRequest): Promise<IpcResponse> {
        try {
            const { workflow_id, is_archived } = (request.payload || {}) as {
                workflow_id?: number
                is_archived?: number
            }
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(TfRecord)
            const where: Record<string, any> = {}
            if (workflow_id !== undefined) {
                where.workflow_id = workflow_id
            }
            if (is_archived !== undefined) {
                where.is_archived = is_archived
            }
            const data = await repo.find({
                where,
                order: { updated_at: 'DESC' }
            })

            const segmentRepo = dataSource.getRepository(TfRecordWorkflowSegment)
            const segmentIds = data.map((r) => r.current_segment_id).filter(Boolean)
            const segments =
                segmentIds.length > 0 ? await segmentRepo.findBy({ id: In(segmentIds) }) : []
            const segmentMap = new Map(segments.map((s) => [s.id, s]))

            const result = toPlain(data).map((r: any) => ({
                ...r,
                current_segment: segmentMap.get(r.current_segment_id) || null
            }))

            return { status: IpcStatus.SUCCESS, message: '查询成功', data: result }
        } catch (error) {
            return {
                status: IpcStatus.ERROR,
                message: '查询失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    }
}

export class RecordChangeStatusHandler implements IpcHandler {
    readonly operation = IpcType.RECORD_CHANGE_STATUS

    async handle(request: IpcRequest): Promise<IpcResponse> {
        try {
            const { id, to_segment_id, note } = request.payload as {
                id: number
                to_segment_id: number
                note?: string
            }
            const dataSource = getDataSource()
            const recordRepo = dataSource.getRepository(TfRecord)
            const logRepo = dataSource.getRepository(TfRecordLog)
            const segmentRepo = dataSource.getRepository(TfRecordWorkflowSegment)

            const record = await recordRepo.findOneBy({ id })
            if (!record) {
                return { status: IpcStatus.NOT_FOUND, message: '记录不存在' }
            }

            const segment = await segmentRepo.findOneBy({ id: to_segment_id })
            if (!segment) {
                return { status: IpcStatus.NOT_FOUND, message: '目标状态段不存在' }
            }

            const from_segment_id = record.current_segment_id

            const log = logRepo.create({
                record_id: id,
                from_segment_id,
                to_segment_id,
                note: note || undefined
            } as any)
            await logRepo.save(log)

            record.current_segment_id = to_segment_id
            record.updated_at = new Date()
            const saved = await recordRepo.save(record)

            return {
                status: IpcStatus.SUCCESS,
                message: '状态变更成功',
                data: { ...toPlain(saved), current_segment: toPlain(segment) }
            }
        } catch (error) {
            return {
                status: IpcStatus.ERROR,
                message: '状态变更失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    }
}

export class RecordArchiveHandler implements IpcHandler {
    readonly operation = IpcType.RECORD_ARCHIVE

    async handle(request: IpcRequest): Promise<IpcResponse> {
        try {
            const { id } = request.payload as { id: number }
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(TfRecord)
            const existing = await repo.findOneBy({ id })
            if (!existing) {
                return { status: IpcStatus.NOT_FOUND, message: '记录不存在' }
            }
            existing.is_archived = 1
            existing.updated_at = new Date()
            const saved = await repo.save(existing)
            return { status: IpcStatus.SUCCESS, message: '归档成功', data: toPlain(saved) }
        } catch (error) {
            return {
                status: IpcStatus.ERROR,
                message: '归档失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    }
}

export class RecordUnarchiveHandler implements IpcHandler {
    readonly operation = IpcType.RECORD_UNARCHIVE

    async handle(request: IpcRequest): Promise<IpcResponse> {
        try {
            const { id } = request.payload as { id: number }
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(TfRecord)
            const existing = await repo.findOneBy({ id })
            if (!existing) {
                return { status: IpcStatus.NOT_FOUND, message: '记录不存在' }
            }
            existing.is_archived = 0
            existing.updated_at = new Date()
            const saved = await repo.save(existing)
            return { status: IpcStatus.SUCCESS, message: '取消归档成功', data: toPlain(saved) }
        } catch (error) {
            return {
                status: IpcStatus.ERROR,
                message: '取消归档失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    }
}
