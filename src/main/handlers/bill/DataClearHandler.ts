import { IpcHandler } from './BaseHandler'
import { IpcResponse, IpcStatus, IpcType } from '@shared/types'
import { getDataSource } from '../../database'
import { Expense } from '../../entities/Expense'
import { AccountBalance } from '../../entities/AccountBalance'
import { Account } from '../../entities/Account'
import { ExpenseCategory } from '../../entities/ExpenseCategory'
import { Asset } from '../../entities/Asset'

export class DataClearAllHandler implements IpcHandler {
    readonly operation = IpcType.DATA_CLEAR_ALL

    async handle(): Promise<IpcResponse> {
        try {
            const ds = getDataSource()
            await ds.getRepository(Expense).clear()
            await ds.getRepository(AccountBalance).clear()
            await ds.getRepository(Account).clear()
            await ds.getRepository(ExpenseCategory).clear()
            await ds.getRepository(Asset).clear()
            return { status: IpcStatus.SUCCESS, message: '已清空所有数据' }
        } catch (error) {
            return {
                status: IpcStatus.ERROR,
                message: '清空数据失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    }
}
