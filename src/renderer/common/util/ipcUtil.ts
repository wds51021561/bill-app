import { IpcRequest, IpcResponse, IpcStatus, IpcType } from '@shared/types'
import { Notification } from '@arco-design/web-vue'

const ipcApi = window.api

export const sendIpc = async (
    type: IpcType,
    param?: any,
    success?: (resp: IpcResponse) => void,
    errTip?: string,
    fail?: (resp: IpcResponse) => void
): Promise<void> => {
    const req: IpcRequest = {
        operation: type,
        payload: { ...param }
    }
    let resp: IpcResponse
    try {
        resp = await ipcApi.sendRequest(req)
    } catch (err) {
        console.error('sendIpc error:', err)
        resp = {
            status: IpcStatus.ERROR,
            message: errTip || '调用ipc异常',
            error: err
        }
    }

    if (resp.status === IpcStatus.SUCCESS && success) {
        success(resp)
        return
    }

    if (resp.status === IpcStatus.ERROR && !fail) {
        defErr(resp, errTip)
        return
    }

    if (resp.status === IpcStatus.NOT_FOUND) {
        if (fail) {
            fail(resp)
        } else {
            defNotFound(resp, errTip)
        }
        return
    }

    if (fail) {
        fail(resp)
    } else {
        defFail(resp, errTip)
    }
}

const defErr = (resp: IpcResponse, errTip?: string): void => {
    if (resp.status === IpcStatus.ERROR) {
        Notification.error({
            title: errTip || 'Error',
            content: resp.message + resp.error
        })
    }
}

const defNotFound = (resp: IpcResponse, errTip?: string): void => {
    Notification.warning({
        title: errTip || 'Not Found',
        content: resp.message
    })
}

const defFail = (resp: IpcResponse, errTip?: string): void => {
    if (resp.status === IpcStatus.FAIL) {
        Notification.error({
            title: errTip || 'Fail',
            content: resp.message
        })
    }
}
