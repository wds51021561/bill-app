import { ipcMain } from 'electron'
import { IpcRequest, IpcResponse, IpcStatus, IpcType } from '@shared/types'
import { IpcHandler } from './handlers/BaseHandler'
import { allHandlers } from './handlers'

class IpcHandlerRegistry {
    private handlers = new Map<IpcType, IpcHandler>()

    register(handler: IpcHandler): void {
        this.handlers.set(handler.operation, handler)
    }

    registerAll(handlerClasses: Array<new () => IpcHandler>): void {
        handlerClasses.forEach((HandlerClass) => {
            const handler = new HandlerClass()
            this.register(handler)
        })
    }

    getHandler(operation: IpcType): IpcHandler | undefined {
        return this.handlers.get(operation)
    }
}

export const ipcHandlerRegistry = new IpcHandlerRegistry()

const registerAllHandlers = (): void => {
    ipcHandlerRegistry.registerAll(allHandlers)
}

export const setupApiHandler = (): void => {
    registerAllHandlers()

    ipcMain.handle('api:request', async (_, request: IpcRequest): Promise<IpcResponse> => {
        try {
            const handler = ipcHandlerRegistry.getHandler(request.operation)
            if (handler) {
                return await handler.handle(request)
            } else {
                return {
                    status: IpcStatus.NOT_FOUND,
                    message: '未知操作类型'
                }
            }
        } catch (error) {
            console.error('API请求处理错误:', error)
            return {
                status: IpcStatus.ERROR,
                message: '请求处理失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    })
}
