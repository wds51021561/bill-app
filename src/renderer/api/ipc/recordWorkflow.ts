import { IpcResponse, IpcType } from '@shared/types'
import { sendIpc } from '@renderer/common/util/ipcUtil'

export const recordWorkflowIpc = {
    create: async (
        param?: any,
        success?: (resp: IpcResponse) => void,
        errTip?: string,
        fail?: (resp: IpcResponse) => void
    ): Promise<void> => await sendIpc(IpcType.RECORD_WORKFLOW_CREATE, param, success, errTip, fail),
    update: async (
        param?: any,
        success?: (resp: IpcResponse) => void,
        errTip?: string,
        fail?: (resp: IpcResponse) => void
    ): Promise<void> => await sendIpc(IpcType.RECORD_WORKFLOW_UPDATE, param, success, errTip, fail),
    delete: async (
        param?: any,
        success?: (resp: IpcResponse) => void,
        errTip?: string,
        fail?: (resp: IpcResponse) => void
    ): Promise<void> => await sendIpc(IpcType.RECORD_WORKFLOW_DELETE, param, success, errTip, fail),
    findAll: async (
        param?: any,
        success?: (resp: IpcResponse) => void,
        errTip?: string,
        fail?: (resp: IpcResponse) => void
    ): Promise<void> =>
        await sendIpc(IpcType.RECORD_WORKFLOW_FIND_ALL, param, success, errTip, fail)
}
