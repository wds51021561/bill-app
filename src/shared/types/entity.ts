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

export interface ITfRecordWorkflow {
    id: number
    name: string
    icon: string
    created_at: Date
}

export interface ITfRecordWorkflowSegment {
    id: number
    workflow_id: number
    name: string
    sort_order: number
    color: string
    created_at: Date
}

export interface ITfRecord {
    id: number
    workflow_id: number
    title: string
    description: string | null
    current_segment_id: number
    is_archived: number
    created_at: Date
    updated_at: Date
}

export interface ITfRecordLog {
    id: number
    record_id: number
    from_segment_id: number | null
    to_segment_id: number
    note: string | null
    created_at: Date
}
