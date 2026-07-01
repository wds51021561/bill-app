import { IpcResponse, IpcType } from '@shared/types'
import { sendIpc } from '@renderer/common/util/ipcUtil'

export { expenseIpc } from './expense'
export { accountBalanceIpc } from './accountBalance'
export { accountIpc } from './account'
export { expenseCategoryIpc } from './expenseCategory'
export { assetIpc } from './asset'
export { recordWorkflowIpc } from './recordWorkflow'
export { recordSegmentIpc } from './recordSegment'
export { recordIpc } from './record'
export { recordLogIpc } from './recordLog'

export const dataClearAll = async (
    param?: any,
    success?: (resp: IpcResponse) => void,
    errTip?: string,
    fail?: (resp: IpcResponse) => void
): Promise<void> => await sendIpc(IpcType.DATA_CLEAR_ALL, param, success, errTip, fail)
