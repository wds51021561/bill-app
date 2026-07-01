import { IpcHandler, toPlain } from './BaseHandler'
import { IpcRequest, IpcResponse, IpcStatus, IpcType } from '@shared/types'
import { getDataSource } from '../../database'
import { AccountBalance } from '../../entities/AccountBalance'
import { Account } from '../../entities/Account'

export class AccountBalanceSaveHandler implements IpcHandler {
    readonly operation = IpcType.ACCOUNT_BALANCE_SAVE

    async handle(request: IpcRequest): Promise<IpcResponse> {
        try {
            const { date, accounts } = request.payload as {
                date: string
                accounts: { name: string; amount: number }[]
            }
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(AccountBalance)

            for (const acc of accounts) {
                const existing = await repo.findOneBy({
                    date,
                    account_name: acc.name
                })
                if (existing) {
                    existing.amount = acc.amount
                    await repo.save(existing)
                } else {
                    await repo.save(
                        repo.create({
                            date,
                            account_name: acc.name,
                            amount: acc.amount
                        })
                    )
                }
            }

            return { status: IpcStatus.SUCCESS, message: '保存账户余额成功' }
        } catch (error) {
            return {
                status: IpcStatus.ERROR,
                message: '保存账户余额失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    }
}

export class AccountBalanceDeleteMonthHandler implements IpcHandler {
    readonly operation = IpcType.ACCOUNT_BALANCE_DELETE_MONTH

    async handle(request: IpcRequest): Promise<IpcResponse> {
        try {
            const { date } = request.payload as { date: string }
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(AccountBalance)
            await repo.delete({ date })
            return { status: IpcStatus.SUCCESS, message: '删除月度余额成功' }
        } catch (error) {
            return {
                status: IpcStatus.ERROR,
                message: '删除月度余额失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    }
}

export class AccountBalanceFindAllHandler implements IpcHandler {
    readonly operation = IpcType.ACCOUNT_BALANCE_FIND_ALL

    async handle(): Promise<IpcResponse> {
        try {
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(AccountBalance)
            const all = await repo.find({
                order: { date: 'DESC', account_name: 'ASC' }
            })

            const grouped: Record<string, { name: string; amount: number }[]> = {}
            for (const row of all) {
                const key = row.date
                if (!grouped[key]) grouped[key] = []
                grouped[key].push({
                    name: row.account_name,
                    amount: row.amount
                })
            }

            const data = Object.entries(grouped).map(([date, accounts]) => ({
                date,
                accounts
            }))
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

export class AccountBalanceFindAccountsHandler implements IpcHandler {
    readonly operation = IpcType.ACCOUNT_BALANCE_FIND_ACCOUNTS

    async handle(): Promise<IpcResponse> {
        try {
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(Account)
            const accounts = await repo.find({ order: { sort_order: 'ASC' } })
            return {
                status: IpcStatus.SUCCESS,
                message: '查询成功',
                data: toPlain(accounts.map((a) => a.name))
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
