import * as ExpenseHandler from './bill/ExpenseHandler'
import * as AccountBalanceHandler from './bill/AccountBalanceHandler'
import * as AccountHandler from './bill/AccountHandler'
import * as ExpenseCategoryHandler from './bill/ExpenseCategoryHandler'
import * as AssetHandler from './bill/AssetHandler'
import * as DataClearHandler from './bill/DataClearHandler'

export const allHandlers = [
    ...Object.values(ExpenseHandler),
    ...Object.values(AccountBalanceHandler),
    ...Object.values(AccountHandler),
    ...Object.values(ExpenseCategoryHandler),
    ...Object.values(AssetHandler),
    ...Object.values(DataClearHandler)
]
