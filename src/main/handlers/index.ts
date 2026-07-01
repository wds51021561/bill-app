import * as ExpenseHandler from './ExpenseHandler'
import * as AccountBalanceHandler from './AccountBalanceHandler'
import * as AccountHandler from './AccountHandler'
import * as ExpenseCategoryHandler from './ExpenseCategoryHandler'
import * as AssetHandler from './AssetHandler'
import * as DataClearHandler from './DataClearHandler'

export const allHandlers = [
    ...Object.values(ExpenseHandler),
    ...Object.values(AccountBalanceHandler),
    ...Object.values(AccountHandler),
    ...Object.values(ExpenseCategoryHandler),
    ...Object.values(AssetHandler),
    ...Object.values(DataClearHandler)
]
