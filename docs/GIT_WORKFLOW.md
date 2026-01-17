# Git 版本控制工作流指南

本项目采用 **Main-Dev 双分支** 模型进行版本控制。

## 🌳 分支策略

| 分支 | 说明 | 权限/用途 |
|------|------|-----------|
| **`main`** | **主分支** (稳定版) | 仅用于发布稳定版本，代码必须经过验证。**不可直接推送**，只能通过合并入库。 |
| **`dev`** | **开发分支** (工作流) | 日常开发、功能迭代、调试都在此分支进行。 |

---

## 🛠️ 日常开发流程 (在 `dev` 分支)

### 1. 确认当前分支
```bash
git branch
# 确认星号 * 在 dev 前面
# 如果不在，切换分支：
git checkout dev
```

### 2. 提交代码
开发完成一个功能点后：

```bash
# 查看修改状态
git status

# 添加修改文件
git add .

# 提交说明 (清晰描述改动)
git commit -m "feat: 新增本体提取 Skill"
# 或
git commit -m "fix: 修复 Excel 格式化脚本 bug"
```

> **Commit 规范建议**:
> - `feat`: 新功能
> - `fix`: 修复 bug
> - `docs`: 文档修改
> - `style`: 格式调整 (不影响代码运逻辑)
> - `refactor`: 代码重构

---

## 🚀 发布流程 (合并到 `main`)

当 `dev` 分支的功能测试通过，准备发布稳定版时：

```bash
# 1. 切换到 main 分支
git checkout main

# 2. 合并 dev 分支的改动
git merge dev

# 3. (可选) 打上版本标签
git tag -a v1.0.0 -m "Release version 1.0.0"

# 4. 切换回 dev 继续开发
git checkout dev
```

---

## 🚑 紧急修复 (Hotfix)

如果生产环境 (`main`) 发现严重 Bug，需要立即修复：

```bash
# 1. 从 main 切出修复分支
git checkout main
git checkout -b hotfix-bug-name

# 2. 修复代码并提交
git add .
git commit -m "fix: 紧急修复 XXX 问题"

# 3. 合并回 main
git checkout main
git merge hotfix-bug-name

# 4. 同时必须合并回 dev (保证开发分支也有修复)
git checkout dev
git merge hotfix-bug-name

# 5. 删除临时修复分支
git branch -d hotfix-bug-name
```
