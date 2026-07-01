export interface IExpense {
    id: number
    month_date: string
    date: string
    category: string
    name: string
    amount: number
    remark: string | null
    flag: string | null
    created_at: Date
}

export interface IAccountBalance {
    id: number
    date: string
    account_name: string
    amount: number
    created_at: Date
}

export interface IAccount {
    id: number
    name: string
    sort_order: number
    created_at: Date
}

export interface IExpenseCategory {
    id: number
    name: string
    sort_order: number
    created_at: Date
}

export interface IAsset {
    id: number
    name: string
    category: string
    price: number
    status: string
    created_at: Date
}
