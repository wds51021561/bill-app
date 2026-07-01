# Bill App — Agent Guide

## 快速开始

```bash
npm install          # 使用 .npmrc（electron 镜像走 npmmirror）
npm run dev          # electron-vite 开发服务器
npm run lint         # ESLint 9（--cache，.eslintcache 已在 .gitignore 中）
npm run typecheck    # tsc (node) + vue-tsc (web)
npm run build        # typecheck -> electron-vite 构建
npm run build:win    # build -> electron-builder（NSIS + portable）
npm run format       # prettier 格式化 src/**/*.{ts,vue,css,less}
```

提交前务必按 `lint -> typecheck -> build` 顺序执行。

## 项目结构

```
src/
  main/           Electron 主进程（TypeORM、IPC handlers、实体）
  preload/        contextBridge：暴露 window.api.sendRequest() + selectExcel()
  renderer/       Vue 3 + Arco Design Vue（ArcoVue、ArcoVueIcon）
  shared/types/   IpcType 枚举、IpcRequest/IpcResponse 接口
out/              electron-vite 构建产物（不提交）
data/             SQLite 数据库（不提交，已在 .gitignore 中）
```

## 架构

- **IPC**：单一通道 `ipcMain.handle('api:request')`，根据 `IpcType` 枚举分发到 `IpcHandler` 类。新增 handler：在 `src/main/handlers/` 中创建实现 `IpcHandler` 的类，导出即可自动注册（通过 `src/main/handlers/index.ts`）。
- **数据库**：TypeORM + SQLite（`better-sqlite3`）。`synchronize: true` — 无迁移。开发环境 DB 路径：`cwd()/data/database.db`；生产环境：`exe 目录/data/database.db`。
- **路由**：`createWebHashHistory()` — 所有路径在 `#/` 下。路由定义在 `src/renderer/common/router/index.ts`，meta 使用 `title`、`icon`、`group` 生成侧边栏菜单。
- **5 个 CRUD 模块**：`Expense`（记录 + 统计 + Excel 导入）、`Account`、`AccountBalance`、`ExpenseCategory`、`Asset`。
- **Excel 导入**（ExpenseImportHandler）读取指定工作表名：`大额开销`、`账本`、`枚举`、`Sheet1`。
- **别名**：`@shared/*` → `src/shared/*`，`@renderer/*` → `src/renderer/*`（在 `electron.vite.config.ts` 和两个 tsconfig 中配置）。
- **TypeORM**：`@PrimaryGeneratedColumn`、`@Column`，`BaseHandler.ts` 中的 `toPlain()` 辅助方法通过 JSON 序列化实体对象。
- **安全**：`contextIsolation: true`、`nodeIntegration: false`、`sandbox: false`、`webSecurity: false`。
- **主题**：`main.ts` 中通过 `document.body.setAttribute('arco-theme', 'dark')` 启用暗色模式。

## 约定

- 新增 IPC 操作：在 `src/shared/types/ipc.ts` 的 `IpcType` 枚举中添加条目，在 `src/main/handlers/` 中创建 handler 类，在 `src/renderer/api/ipc/` 中添加调用函数。
- Handler 模式：`readonly operation = IpcType.X`，`async handle(request: IpcRequest): Promise<IpcResponse>`。
- `IpcResponse` 状态值：`SUCCESS`、`ERROR`、`NOT_FOUND`、`VALIDATION_ERROR`、`FAIL`。
- 所有 handler 类单独导出，通过 `src/main/handlers/index.ts` 自动发现 — 无需手动注册。
- 返回数据前使用 `BaseHandler.ts` 中的 `toPlain()` 序列化实体对象。
- 本项目未配置测试框架，无测试。
- 所有页面无特殊要求时铺满窗口：使用 `common.css` 中全局定义的 `.page-container` 类（flex 列布局 + 全高），每个页面根元素统一用 `<div class="page-container">`，无需额外 scoped 样式。`max-width` 全局未设置，表格通过 `.arco-table` 规则自动填充剩余高度。
- `<a-select>` 必须添加 `allow-clear` 属性，否则用户选择后无法清空。

## 注意事项

- 锁文件为 `package-lock.json`（npm）。不要使用 yarn 或 pnpm。
- `.npmrc` 强制 electron 镜像走 npmmirror.com。首次 `npm install` 如果 electron 二进制缓存未命中可能会失败，重试即可。
- `electron-builder.yml` 中 `files` 配置排除了 `AGENTS.md`（`!{AGENTS.md}`）。
- `data/` 在 `.gitignore` 中 — 数据库与环境相关，绝不提交。
