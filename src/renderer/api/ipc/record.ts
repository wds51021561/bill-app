import { IpcResponse, IpcType } from '@shared/types'
import { sendIpc } from '@renderer/common/util/ipcUtil'

export const recordIpc = {
    create: async (
        param?: any,
        success?: (resp: IpcResponse) => void,
        errTip?: string,
        fail?: (resp: IpcResponse) => void
    ): Promise<void> => await sendIpc(IpcType.RECORD_CREATE, param, success, errTip, fail),
    update: async (
        param?: any,
        success?: (resp: IpcResponse) => void,
        errTip?: string,
        fail?: (resp: IpcResponse) => void
    ): Promise<void> => await sendIpc(IpcType.RECORD_UPDATE, param, success, errTip, fail),
    delete: async (
        param?: any,
        success?: (resp: IpcResponse) => void,
        errTip?: string,
        fail?: (resp: IpcResponse) => void
    ): Promise<void> => await sendIpc(IpcType.RECORD_DELETE, param, success, errTip, fail),
    findAll: async (
        param?: any,
        success?: (resp: IpcResponse) => void,
        errTip?: string,
        fail?: (resp: IpcResponse) => void
    ): Promise<void> => await sendIpc(IpcType.RECORD_FIND_ALL, param, success, errTip, fail),
    changeStatus: async (
        param?: any,
        success?: (resp: IpcResponse) => void,
        errTip?: string,
        fail?: (resp: IpcResponse) => void
    ): Promise<void> => await sendIpc(IpcType.RECORD_CHANGE_STATUS, param, success, errTip, fail),
    archive: async (
        param?: any,
        success?: (resp: IpcResponse) => void,
        errTip?: string,
        fail?: (resp: IpcResponse) => void
    ): Promise<void> => await sendIpc(IpcType.RECORD_ARCHIVE, param, success, errTip, fail),
    unarchive: async (
        param?: any,
        success?: (resp: IpcResponse) => void,
        errTip?: string,
        fail?: (resp: IpcResponse) => void
    ): Promise<void> => await sendIpc(IpcType.RECORD_UNARCHIVE, param, success, errTip, fail)
}
