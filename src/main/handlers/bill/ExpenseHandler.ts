import { IpcHandler, toPlain } from './BaseHandler'
import { IpcRequest, IpcResponse, IpcStatus, IpcType } from '@shared/types'
import { getDataSource } from '../../database'
import { Expense } from '../../entities/Expense'
import { Account } from '../../entities/Account'
import { AccountBalance } from '../../entities/AccountBalance'
import { ExpenseCategory } from '../../entities/ExpenseCategory'
import { Asset } from '../../entities/Asset'
import * as XLSX from 'xlsx'

export class ExpenseCreateHandler implements IpcHandler {
    readonly operation = IpcType.EXPENSE_CREATE

    async handle(request: IpcRequest): Promise<IpcResponse> {
        try {
            const data = request.payload as Partial<Expense>
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(Expense)
            const expense = repo.create(data)
            const saved = await repo.save(expense)
            return {
                status: IpcStatus.SUCCESS,
                message: '创建消费记录成功',
                data: toPlain(saved)
            }
        } catch (error) {
            return {
                status: IpcStatus.ERROR,
                message: '创建消费记录失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    }
}

export class ExpenseUpdateHandler implements IpcHandler {
    readonly operation = IpcType.EXPENSE_UPDATE

    async handle(request: IpcRequest): Promise<IpcResponse> {
        try {
            const data = request.payload as Expense
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(Expense)
            const existing = await repo.findOneBy({ id: data.id })
            if (!existing) {
                return {
                    status: IpcStatus.NOT_FOUND,
                    message: '消费记录不存在'
                }
            }
            Object.assign(existing, data)
            const saved = await repo.save(existing)
            return {
                status: IpcStatus.SUCCESS,
                message: '更新消费记录成功',
                data: toPlain(saved)
            }
        } catch (error) {
            return {
                status: IpcStatus.ERROR,
                message: '更新消费记录失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    }
}

export class ExpenseDeleteHandler implements IpcHandler {
    readonly operation = IpcType.EXPENSE_DELETE

    async handle(request: IpcRequest): Promise<IpcResponse> {
        try {
            const { id } = request.payload as { id: number }
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(Expense)
            const result = await repo.delete(id)
            if (result.affected === 0) {
                return {
                    status: IpcStatus.NOT_FOUND,
                    message: '消费记录不存在'
                }
            }
            return { status: IpcStatus.SUCCESS, message: '删除消费记录成功' }
        } catch (error) {
            return {
                status: IpcStatus.ERROR,
                message: '删除消费记录失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    }
}

export class ExpenseFindAllHandler implements IpcHandler {
    readonly operation = IpcType.EXPENSE_FIND_ALL

    async handle(request: IpcRequest): Promise<IpcResponse> {
        try {
            const payload = request.payload as
                { month_date?: string; category?: string } | undefined
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(Expense)
            const where: Record<string, any> = {}
            if (payload?.month_date) {
                where.month_date = payload.month_date
            }
            if (payload?.category) {
                where.category = payload.category
            }
            const data = await repo.find({ where, order: { date: 'DESC' } })
            return {
                status: IpcStatus.SUCCESS,
                message: '查询消费记录成功',
                data: toPlain(data)
            }
        } catch (error) {
            return {
                status: IpcStatus.ERROR,
                message: '查询消费记录失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    }
}

export class ExpenseImportHandler implements IpcHandler {
    readonly operation = IpcType.EXPENSE_IMPORT

    async handle(request: IpcRequest): Promise<IpcResponse> {
        try {
            const { filePath } = request.payload as { filePath: string }
            const workbook = XLSX.readFile(filePath)
            const dataSource = getDataSource()

            let imported = 0
            let failed = 0

            const fmtDate = (v: any): string => {
                if (!v && v !== 0) return ''
                if (typeof v === 'number') {
                    const d = new Date(Date.UTC(1899, 11, 30 + Math.floor(v)))
                    const y = d.getUTCFullYear()
                    const m = String(d.getUTCMonth() + 1).padStart(2, '0')
                    const day = String(d.getUTCDate()).padStart(2, '0')
                    return `${y}-${m}-${day}`
                }
                const d = new Date(v)
                if (isNaN(d.getTime())) return ''
                const y = d.getFullYear()
                const m = String(d.getMonth() + 1).padStart(2, '0')
                const day = String(d.getDate()).padStart(2, '0')
                return `${y}-${m}-${day}`
            }

            if (workbook.SheetNames.includes('大额开销')) {
                const ws = workbook.Sheets['大额开销']
                const rows = XLSX.utils.sheet_to_json<Record<string, any>>(ws)
                const repo = dataSource.getRepository(Expense)
                for (const row of rows) {
                    try {
                        const expense = repo.create({
                            month_date: fmtDate(row['年月']),
                            date: fmtDate(row['日期']),
                            category: String(row['类别'] || ''),
                            name: String(row['名称'] || ''),
                            amount: Number(row['金额']) || 0,
                            remark: row['备注'] ? String(row['备注']) : null,
                            flag: row['标记'] ? String(row['标记']) : null
                        })
                        await repo.save(expense)
                        imported++
                    } catch {
                        failed++
                    }
                }
            }

            if (workbook.SheetNames.includes('账本')) {
                const ws = workbook.Sheets['账本']
                const data = XLSX.utils.sheet_to_json<Record<string, any>>(ws, {
                    header: 1
                })
                if (data.length > 0) {
                    const headers = data[0] as string[]
                    const accountNames = headers.slice(1, -3).filter((h) => h && h.trim())
                    const accountRepo = dataSource.getRepository(Account)
                    const balanceRepo = dataSource.getRepository(AccountBalance)

                    for (const name of accountNames) {
                        const existing = await accountRepo.findOneBy({
                            name: name.trim()
                        })
                        if (!existing) {
                            await accountRepo.save(
                                accountRepo.create({
                                    name: name.trim(),
                                    sort_order: 0
                                })
                            )
                        }
                    }

                    for (let i = 1; i < data.length; i++) {
                        const row = data[i]
                        if (!row || !row[0]) continue
                        const dateStr = fmtDate(row[0])
                        if (!dateStr) continue
                        for (let j = 1; j < headers.length - 2; j++) {
                            const accountName = headers[j]
                            if (!accountName || !accountName.trim()) continue
                            const amount = Number(row[j]) || 0
                            try {
                                const existing = await balanceRepo.findOneBy({
                                    date: dateStr,
                                    account_name: accountName.trim()
                                })
                                if (existing) {
                                    existing.amount = amount
                                    await balanceRepo.save(existing)
                                } else {
                                    await balanceRepo.save(
                                        balanceRepo.create({
                                            date: dateStr,
                                            account_name: accountName.trim(),
                                            amount
                                        })
                                    )
                                }
                                imported++
                            } catch {
                                failed++
                            }
                        }
                    }
                }
            }

            if (workbook.SheetNames.includes('枚举')) {
                const ws = workbook.Sheets['枚举']
                const data = XLSX.utils.sheet_to_json<Record<string, any>>(ws, {
                    header: 1
                })
                const repo = dataSource.getRepository(ExpenseCategory)
                for (const row of data) {
                    const values = Object.values(row).filter((v) => v && String(v).trim())
                    for (let i = 0; i < values.length; i++) {
                        const name = String(values[i]).trim()
                        if (!name) continue
                        try {
                            const existing = await repo.findOneBy({ name })
                            if (!existing) {
                                await repo.save(repo.create({ name, sort_order: i }))
                                imported++
                            }
                        } catch {
                            failed++
                        }
                    }
                }
            }

            if (workbook.SheetNames.includes('Sheet1')) {
                const ws = workbook.Sheets['Sheet1']
                const rows = XLSX.utils.sheet_to_json<Record<string, any>>(ws)
                const repo = dataSource.getRepository(Asset)
                for (const row of rows) {
                    const name = String(row['名称'] || row['name'] || '')
                    if (!name) continue
                    try {
                        await repo.save(
                            repo.create({
                                name,
                                category: String(row['类别'] || row['category'] || ''),
                                price: Number(row['价格'] || row['price']) || 0,
                                status: String(row['状态'] || row['status'] || '')
                            })
                        )
                        imported++
                    } catch {
                        failed++
                    }
                }
            }

            return {
                status: IpcStatus.SUCCESS,
                message: `导入完成：成功 ${imported} 条，失败 ${failed} 条`,
                data: { imported, failed }
            }
        } catch (error) {
            return {
                status: IpcStatus.ERROR,
                message: '导入 Excel 失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    }
}

export class ExpenseStatisticsHandler implements IpcHandler {
    readonly operation = IpcType.EXPENSE_STATISTICS

    async handle(request: IpcRequest): Promise<IpcResponse> {
        try {
            const month_date = (request.payload as { month_date?: string } | undefined)?.month_date
            const dataSource = getDataSource()
            const repo = dataSource.getRepository(Expense)
            const where: Record<string, any> = {}
            if (month_date) {
                where.month_date = month_date
            }
            const expenses = await repo.find({ where })

            const byCategory: Record<string, number> = {}
            let total = 0
            for (const e of expenses) {
                byCategory[e.category] = (byCategory[e.category] || 0) + e.amount
                total += e.amount
            }

            return {
                status: IpcStatus.SUCCESS,
                message: '统计成功',
                data: { byCategory, total, count: expenses.length }
            }
        } catch (error) {
            return {
                status: IpcStatus.ERROR,
                message: '统计失败',
                error: error instanceof Error ? error.message : String(error)
            }
        }
    }
}
