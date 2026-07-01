import { createWebHashHistory, createRouter } from 'vue-router'

import BookkeepingExpense from '@renderer/view/bookkeeping/Expense.vue'
import BookkeepingAccountBalance from '@renderer/view/bookkeeping/AccountBalance.vue'
import BookkeepingCategory from '@renderer/view/bookkeeping/Category.vue'
import BookkeepingAsset from '@renderer/view/bookkeeping/Asset.vue'
import BookkeepingAccount from '@renderer/view/bookkeeping/Account.vue'

import type { RouteRecordRaw } from 'vue-router'

interface MenuMeta {
    title: string
    icon?: string
    group: string
    hidden?: boolean
}

declare module 'vue-router' {
    interface RouteMeta extends MenuMeta {}
}

const routes: RouteRecordRaw[] = [
    { path: '/', redirect: '/bookkeeping/expense' },
    {
        path: '/bookkeeping/expense',
        component: BookkeepingExpense,
        meta: { title: '消费记录', icon: '💰', group: 'bookkeeping' }
    },
    {
        path: '/bookkeeping/account',
        component: BookkeepingAccount,
        meta: { title: '账户管理', icon: '💳', group: 'bookkeeping' }
    },
    {
        path: '/bookkeeping/account-balance',
        component: BookkeepingAccountBalance,
        meta: { title: '账户余额', icon: '🏦', group: 'bookkeeping' }
    },
    {
        path: '/bookkeeping/category',
        component: BookkeepingCategory,
        meta: { title: '消费类别', icon: '🏷️', group: 'bookkeeping' }
    },
    {
        path: '/bookkeeping/asset',
        component: BookkeepingAsset,
        meta: { title: '数码资产', icon: '📱', group: 'bookkeeping' }
    }
]

export const router = createRouter({
    history: createWebHashHistory(),
    routes
})
