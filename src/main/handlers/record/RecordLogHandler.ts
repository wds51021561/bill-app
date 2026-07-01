import { IpcHandler, toPlain } from '../bill/BaseHandler'
import { IpcRequest, IpcResponse, IpcStatus, IpcType } from '@shared/types'
import { getDataSource } from '../../database'
import { TfRecordLog } from '../../entities/TfRecordLog'
import { TfRecordWorkflowSegment } from '../../entities/TfRecordWorkflowSegment'
import { In } from 'typeorm'

export class RecordLogFindByRecordHandler implements IpcHandler {
    readonly operation = IpcType.RECORD_LOG_FIND_BY_RECORD

    async handle(request: IpcRequest): Promise<IpcResponse> {
        try {
            const { record_id } = request.payload as { record_id: number }
            const dataSource = getDataSource()
            const logRepo = dataSource.getRepository(TfRecordLog)
            const segmentRepo = dataSource.getRepository(TfRecordWorkflowSegment)

            const logs = await logRepo.find({
                where: { record_id },
                order: { created_at: 'DESC' }
            })

            const segmentIds = new Set<number>()
            logs.forEach((l) => {
                if (l.from_segment_id) segmentIds.add(l.from_segment_id)
                segmentIds.add(l.to_segment_id)
            })
            const segments =
                segmentIds.size > 0 ? await segmentRepo.findBy({ id: In([...segmentIds]) }) : []
            const segmentMap = new Map(segments.map((s) => [s.id, s]))

            const result = toPlain(logs).map((l: any) => ({
                ...l,
                from_segment: l.from_segment_id ? segmentMap.get(l.from_segment_id) || null : null,
                to_segment: segmentMap.get(l.to_segment_id) || null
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
