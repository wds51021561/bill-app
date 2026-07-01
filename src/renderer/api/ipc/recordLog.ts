import { IpcResponse, IpcType } from '@shared/types'
import { sendIpc } from '@renderer/common/util/ipcUtil'

export const recordLogIpc = {
    findByRecord: async (
        param?: any,
        success?: (resp: IpcResponse) => void,
        errTip?: string,
        fail?: (resp: IpcResponse) => void
    ): Promise<void> =>
        await sendIpc(IpcType.RECORD_LOG_FIND_BY_RECORD, param, success, errTip, fail)
}
