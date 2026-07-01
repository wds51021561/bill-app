import { IpcHandler, toPlain } from './BaseHandler'
import { IpcRequest, IpcResponse, IpcStatus, IpcType } from '@shared/types'
import { getDataSource } from '../../database'
import { Asset } from '../../entities/Asset'

export class AssetCreateHandler implements IpcHandler {
    readonly operation = IpcType.ASSET_CREATE

    async handle(request: IpcRequest): Promise<IpcResponse> {
        try {
            const data = request.payload as Partial<Asset>
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(Asset)
            const asset = repo.create(data)
            const saved = await repo.save(asset)
            return {
                status: IpcStatus.SUCCESS,
                message: '创建资产成功',
                data: toPlain(saved)
            }
        } catch (error) {
            return {
                status: IpcStatus.ERROR,
                message: '创建资产失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    }
}

export class AssetUpdateHandler implements IpcHandler {
    readonly operation = IpcType.ASSET_UPDATE

    async handle(request: IpcRequest): Promise<IpcResponse> {
        try {
            const data = request.payload as Asset
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(Asset)
            const existing = await repo.findOneBy({ id: data.id })
            if (!existing) {
                return { status: IpcStatus.NOT_FOUND, message: '资产不存在' }
            }
            Object.assign(existing, data)
            const saved = await repo.save(existing)
            return {
                status: IpcStatus.SUCCESS,
                message: '更新资产成功',
                data: toPlain(saved)
            }
        } catch (error) {
            return {
                status: IpcStatus.ERROR,
                message: '更新资产失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    }
}

export class AssetDeleteHandler implements IpcHandler {
    readonly operation = IpcType.ASSET_DELETE

    async handle(request: IpcRequest): Promise<IpcResponse> {
        try {
            const { id } = request.payload as { id: number }
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(Asset)
            const result = await repo.delete(id)
            if (result.affected === 0) {
                return { status: IpcStatus.NOT_FOUND, message: '资产不存在' }
            }
            return { status: IpcStatus.SUCCESS, message: '删除资产成功' }
        } catch (error) {
            return {
                status: IpcStatus.ERROR,
                message: '删除资产失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    }
}

export class AssetFindAllHandler implements IpcHandler {
    readonly operation = IpcType.ASSET_FIND_ALL

    async handle(): Promise<IpcResponse> {
        try {
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(Asset)
            const data = await repo.find({ order: { created_at: 'DESC' } })
            return {
                status: IpcStatus.SUCCESS,
                message: '查询成功',
                data: toPlain(data)
            }
        } catch (error) {
            return {
                status: IpcStatus.ERROR,
                message: '查询失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    }
}
