import { ElectronAPI } from '@electron-toolkit/preload'
import type { IpcRequest, IpcResponse } from '@shared/types'

declare global {
    interface Window {
        electron: ElectronAPI
        api: {
            sendRequest: <T = any>(request: IpcRequest) => Promise<IpcResponse<T>>
            selectExcel: () => Promise<string | null>
        }
    }
}
