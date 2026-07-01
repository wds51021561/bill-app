import { contextBridge, ipcRenderer } from 'electron'
import { electronAPI } from '@electron-toolkit/preload'
import type { IpcRequest, IpcResponse } from '@shared/types'

const api = {
    sendRequest: <T = any>(request: IpcRequest): Promise<IpcResponse<T>> =>
        ipcRenderer.invoke('api:request', request),
    selectExcel: (): Promise<string | null> => ipcRenderer.invoke('dialog:selectExcel')
}

if (process.contextIsolated) {
    try {
        contextBridge.exposeInMainWorld('electron', electronAPI)
        contextBridge.exposeInMainWorld('api', api)
    } catch (error) {
        console.error(error)
    }
} else {
    // @ts-ignore context isolation is disabled, directly assign to window
    window.electron = electronAPI
    // @ts-ignore context isolation is disabled, directly assign to window
    window.api = api
}
