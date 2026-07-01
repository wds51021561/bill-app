import { IpcResponse, IpcType } from '@shared/types'
import { sendIpc } from '@renderer/common/util/ipcUtil'

export const recordSegmentIpc = {
    create: async (
        param?: any,
        success?: (resp: IpcResponse) => void,
        errTip?: string,
        fail?: (resp: IpcResponse) => void
    ): Promise<void> => await sendIpc(IpcType.RECORD_SEGMENT_CREATE, param, success, errTip, fail),
    update: async (
        param?: any,
        success?: (resp: IpcResponse) => void,
        errTip?: string,
        fail?: (resp: IpcResponse) => void
    ): Promise<void> => await sendIpc(IpcType.RECORD_SEGMENT_UPDATE, param, success, errTip, fail),
    delete: async (
        param?: any,
        success?: (resp: IpcResponse) => void,
        errTip?: string,
        fail?: (resp: IpcResponse) => void
    ): Promise<void> => await sendIpc(IpcType.RECORD_SEGMENT_DELETE, param, success, errTip, fail),
    findByWorkflow: async (
        param?: any,
        success?: (resp: IpcResponse) => void,
        errTip?: string,
        fail?: (resp: IpcResponse) => void
    ): Promise<void> =>
        await sendIpc(IpcType.RECORD_SEGMENT_FIND_BY_WORKFLOW, param, success, errTip, fail)
}
