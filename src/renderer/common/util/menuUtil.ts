import type { RouteRecordRaw } from 'vue-router'

interface MenuItem {
    key: string
    title: string
    icon?: string
    path: string
}

interface MenuGroup {
    key: string
    title: string
    items: MenuItem[]
}

interface GroupTitleMap {
    [key: string]: string
}

const groupTitles: GroupTitleMap = {
    bookkeeping: '记账',
    record: '记录'
}

export function generateMenuFromRoutes(routes: readonly RouteRecordRaw[]): MenuGroup[] {
    const visibleRoutes = routes.filter((route) => route.meta && !route.meta.hidden && route.path)

    const groups: Record<string, MenuItem[]> = {}

    visibleRoutes.forEach((route) => {
        if (!route.meta || !route.meta.group) return

        const groupKey = route.meta.group
        if (!groups[groupKey]) {
            groups[groupKey] = []
        }

        groups[groupKey].push({
            key: route.path,
            title: route.meta.title,
            icon: route.meta.icon,
            path: route.path
        })
    })

    return Object.entries(groups).map(([key, items]) => ({
        key,
        title: groupTitles[key] || key,
        items
    }))
}
