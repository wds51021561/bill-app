import { IpcRequest, IpcResponse } from '@shared/types'
import { IpcType } from '@shared/types'

export interface IpcHandler {
    operation: IpcType
    handle(request: IpcRequest): Promise<IpcResponse>
}

export function toPlain<T>(obj: T): T {
    return JSON.parse(JSON.stringify(obj))
}
