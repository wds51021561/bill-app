from dataclasses import dataclass


@dataclass
class Expense:
    id: int
    month_date: str
    date: str
    category: str
    name: str
    amount: float
    remark: str | None
    flag: str | None
    created_at: str | None


@dataclass
class AccountBalance:
    id: int
    date: str
    account_name: str
    amount: float
    created_at: str | None


@dataclass
class Account:
    id: int
    name: str
    sort_order: int
    created_at: str | None


@dataclass
class ExpenseCategory:
    id: int
    name: str
    sort_order: int
    created_at: str | None


@dataclass
class Asset:
    id: int
    name: str
    category: str
    price: float
    status: str
    created_at: str | None


@dataclass
class TfRecordWorkflow:
    id: int
    name: str
    icon: str
    created_at: str | None


@dataclass
class TfRecordWorkflowSegment:
    id: int
    workflow_id: int
    name: str
    sort_order: int
    color: str
    created_at: str | None


@dataclass
class TfRecord:
    id: int
    workflow_id: int
    title: str
    description: str | None
    current_segment_id: int
    is_archived: int
    created_at: str | None
    updated_at: str | None


@dataclass
class TfRecordLog:
    id: int
    record_id: int
    from_segment_id: int | None
    to_segment_id: int
    note: str | None
    created_at: str | None
