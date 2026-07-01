import * as ExpenseHandler from './bill/ExpenseHandler'
import * as AccountBalanceHandler from './bill/AccountBalanceHandler'
import * as AccountHandler from './bill/AccountHandler'
import * as ExpenseCategoryHandler from './bill/ExpenseCategoryHandler'
import * as AssetHandler from './bill/AssetHandler'
import * as DataClearHandler from './bill/DataClearHandler'
import * as RecordWorkflowHandler from './record/RecordWorkflowHandler'
import * as RecordSegmentHandler from './record/RecordSegmentHandler'
import * as RecordHandler from './record/RecordHandler'
import * as RecordLogHandler from './record/RecordLogHandler'

export const allHandlers = [
    ...Object.values(ExpenseHandler),
    ...Object.values(AccountBalanceHandler),
    ...Object.values(AccountHandler),
    ...Object.values(ExpenseCategoryHandler),
    ...Object.values(AssetHandler),
    ...Object.values(DataClearHandler),
    ...Object.values(RecordWorkflowHandler),
    ...Object.values(RecordSegmentHandler),
    ...Object.values(RecordHandler),
    ...Object.values(RecordLogHandler)
]
