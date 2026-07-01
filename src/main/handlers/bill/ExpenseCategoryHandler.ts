import { IpcHandler, toPlain } from './BaseHandler'
import { IpcRequest, IpcResponse, IpcStatus, IpcType } from '@shared/types'
import { getDataSource } from '../../database'
import { ExpenseCategory } from '../../entities/ExpenseCategory'

export class ExpenseCategoryCreateHandler implements IpcHandler {
    readonly operation = IpcType.EXPENSE_CATEGORY_CREATE

    async handle(request: IpcRequest): Promise<IpcResponse> {
        try {
            const { name, sort_order } = request.payload as {
                name: string
                sort_order?: number
            }
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(ExpenseCategory)
            const category = repo.create({ name, sort_order: sort_order || 0 })
            const saved = await repo.save(category)
            return {
                status: IpcStatus.SUCCESS,
                message: '创建类别成功',
                data: toPlain(saved)
            }
        } catch (error) {
            return {
                status: IpcStatus.ERROR,
                message: '创建类别失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    }
}

export class ExpenseCategoryDeleteHandler implements IpcHandler {
    readonly operation = IpcType.EXPENSE_CATEGORY_DELETE

    async handle(request: IpcRequest): Promise<IpcResponse> {
        try {
            const { id } = request.payload as { id: number }
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(ExpenseCategory)
            const result = await repo.delete(id)
            if (result.affected === 0) {
                return { status: IpcStatus.NOT_FOUND, message: '类别不存在' }
            }
            return { status: IpcStatus.SUCCESS, message: '删除类别成功' }
        } catch (error) {
            return {
                status: IpcStatus.ERROR,
                message: '删除类别失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    }
}

export class ExpenseCategoryFindAllHandler implements IpcHandler {
    readonly operation = IpcType.EXPENSE_CATEGORY_FIND_ALL

    async handle(): Promise<IpcResponse> {
        try {
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(ExpenseCategory)
            const data = await repo.find({ order: { sort_order: 'ASC' } })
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
