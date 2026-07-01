import { IpcResponse, IpcType } from '@shared/types'
import { sendIpc } from '@renderer/common/util/ipcUtil'

export const assetIpc = {
    create: async (
        param?: any,
        success?: (resp: IpcResponse) => void,
        errTip?: string,
        fail?: (resp: IpcResponse) => void
    ): Promise<void> => await sendIpc(IpcType.ASSET_CREATE, param, success, errTip, fail),
    update: async (
        param?: any,
        success?: (resp: IpcResponse) => void,
        errTip?: string,
        fail?: (resp: IpcResponse) => void
    ): Promise<void> => await sendIpc(IpcType.ASSET_UPDATE, param, success, errTip, fail),
    delete: async (
        param?: any,
        success?: (resp: IpcResponse) => void,
        errTip?: string,
        fail?: (resp: IpcResponse) => void
    ): Promise<void> => await sendIpc(IpcType.ASSET_DELETE, param, success, errTip, fail),
    findAll: async (
        param?: any,
        success?: (resp: IpcResponse) => void,
        errTip?: string,
        fail?: (resp: IpcResponse) => void
    ): Promise<void> => await sendIpc(IpcType.ASSET_FIND_ALL, param, success, errTip, fail)
}
