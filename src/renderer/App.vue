<script setup lang="ts">
import { RouterView } from 'vue-router'
import { ref, computed } from 'vue'
import { router } from '@renderer/common/router'
import { generateMenuFromRoutes } from '@renderer/common/util/menuUtil'

const onCollapse = (): void => {
    collapsed.value = !collapsed.value
}
const onClickMenuItem = (key: string): void => {
    router.push(key)
}

const menuGroups = computed(() => {
    return generateMenuFromRoutes(router.options.routes)
})

const SIDER_WIDTH = ref(76)

const collapsed = ref(true)
</script>

<template>
    <div id="app">
        <a-layout class="layout-demo">
            <a-layout-sider
                theme="dark"
                breakpoint="lg"
                collapsible
                :collapsed-width="64"
                :collapsed="collapsed"
                @collapse="onCollapse"
            >
                <a-menu
                    :collapsed-width="SIDER_WIDTH"
                    :style="{ width: '100%' }"
                    @menu-item-click="onClickMenuItem"
                >
                    <a-sub-menu v-for="group in menuGroups" :key="group.key" :title="group.title">
                        <a-menu-item v-for="item in group.items" :key="item.key">
                            <template v-if="item.icon">{{ item.icon }} </template>
                            {{ item.title }}
                        </a-menu-item>
                    </a-sub-menu>
                </a-menu>
            </a-layout-sider>
            <a-layout>
                <a-layout style="padding: 0">
                    <a-layout-content><RouterView /></a-layout-content>
                </a-layout>
            </a-layout>
        </a-layout>
    </div>
</template>

<style scoped>
.layout-demo {
    height: calc(100vh - 2px);
    background: var(--color-fill-2);
    border: 1px solid var(--color-border);
    margin: 0;
}
.layout-demo :deep(.arco-layout-sider) .logo {
    height: 32px;
    margin: 12px 8px;
    background: rgba(255, 255, 255, 0.2);
}
.layout-demo :deep(.arco-layout-sider-light) .logo {
    background: var(--color-fill-2);
}
.layout-demo :deep(.arco-layout-header) {
    height: 64px;
    line-height: 64px;
    background: var(--color-bg-3);
}
.layout-demo :deep(.arco-layout-footer) {
    height: 48px;
    color: var(--color-text-2);
    font-weight: 400;
    font-size: 14px;
    line-height: 48px;
}
.layout-demo :deep(.arco-layout-content) {
    color: var(--color-text-2);
    font-weight: 400;
    font-size: 14px;
    background: var(--color-bg-3);
}
.layout-demo :deep(.arco-layout-footer),
.layout-demo :deep(.arco-layout-content) {
    display: flex;
    flex-direction: column;
    justify-content: center;
    color: var(--color-white);
    font-size: 16px;
    font-stretch: condensed;
    text-align: center;
}
#app {
    min-height: 100vh;
    margin: 0;
    padding: 0;
}
html,
body,
#app {
    margin: 0;
    padding: 0;
    width: 100%;
    height: 100%;
}
</style>
