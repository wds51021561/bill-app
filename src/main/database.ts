import { DataSource } from 'typeorm'
import { app } from 'electron'
import path from 'path'
import { is } from '@electron-toolkit/utils'
import { Expense } from './entities/Expense'
import { AccountBalance } from './entities/AccountBalance'
import { Account } from './entities/Account'
import { ExpenseCategory } from './entities/ExpenseCategory'
import { Asset } from './entities/Asset'

function getDbPath(): string {
    const dir = is.dev ? process.cwd() : path.dirname(app.getPath('exe'))
    return path.join(dir, 'data', 'database.db')
}

const dbPath = getDbPath()

export const AppDataSource = new DataSource({
    type: 'sqlite',
    database: dbPath,
    entities: [Expense, AccountBalance, Account, ExpenseCategory, Asset],
    synchronize: true,
    logging: false
})

let isInitialized = false

export async function initDatabase(): Promise<DataSource> {
    if (isInitialized) {
        return AppDataSource
    }

    await AppDataSource.initialize()
    isInitialized = true
    return AppDataSource
}

export function getDataSource(): DataSource {
    if (!isInitialized) {
        throw new Error('Database not initialized. Call initDatabase() first.')
    }
    return AppDataSource
}

export async function closeDatabase(): Promise<void> {
    if (isInitialized) {
        await AppDataSource.destroy()
        isInitialized = false
    }
}
