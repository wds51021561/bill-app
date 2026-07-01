import { IpcResponse, IpcType } from '@shared/types'
import { sendIpc } from '@renderer/common/util/ipcUtil'

export const accountIpc = {
    create: async (
        param?: any,
        success?: (resp: IpcResponse) => void,
        errTip?: string,
        fail?: (resp: IpcResponse) => void
    ): Promise<void> => await sendIpc(IpcType.ACCOUNT_CREATE, param, success, errTip, fail),
    delete: async (
        param?: any,
        success?: (resp: IpcResponse) => void,
        errTip?: string,
        fail?: (resp: IpcResponse) => void
    ): Promise<void> => await sendIpc(IpcType.ACCOUNT_DELETE, param, success, errTip, fail),
    findAll: async (
        param?: any,
        success?: (resp: IpcResponse) => void,
        errTip?: string,
        fail?: (resp: IpcResponse) => void
    ): Promise<void> => await sendIpc(IpcType.ACCOUNT_FIND_ALL, param, success, errTip, fail)
}
