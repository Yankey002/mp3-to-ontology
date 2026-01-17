---
name: svo-extractor
description: |
  从结构化剧本中提取 SVO (Subject-Verb-Object) 三元组并生成对照表。
  这是 SVO 本体提取法的第二阶段：SVO 原子提取 (Logic Extraction)。
  当用户需要：(1) 从角色剧本提取 SVO (2) 清理无关段落 (3) 生成剧本+SVO对照 (4) 准备本体映射时使用。
---

# SVO 原子提取 (Logic Extraction)

> **SVO 本体提取法 - 第二阶段**  
> 从结构化剧本中提取 Subject-Verb-Object 三元组，建立逻辑归属关系。

## 🚀 快速开始

### 使用方式

```
用户: 根据 @[CAA_角色剧本.md] 进行 SVO 提取
你: [清理无关段落，提取 SVO，输出剧本+SVO对照]
```

### 工作流程

1. **清理**无关段落（使用 `paragraph_filter.py` 或人工判断）
2. **识别**每个角色-动作对
3. **提取** Subject (施动者) / Verb (动作) / Object (受动对象)
4. **验证**是否符合物理定律
5. **输出**剧本化描述 + SVO 对照表

---

## 📐 SVO 三元组定义

| 元素 | 英文 | 定义 | 来源 |
|------|------|------|------|
| **Subject** | 施动者 | 执行动作的角色 | `[角色: xxx]` 中的角色名 |
| **Verb** | 动作 | 执行的操作 | `动作:` 字段的内容 |
| **Object** | 受动对象 | 动作的目标 | `对象:` 字段或上下文推断 |
| **Condition** | 条件 (可选) | 触发条件 | `触发条件:` 或 `IF...` |
| **Effect** | 效果 (可选) | 状态变化 | `状态流转:` 或 `THEN...` |

### SVO 类型对照

| Subject 类型 | 示例 | 说明 |
|--------------|------|------|
| HumanRole | Employee, FinanceSpecialist, Approver | 人员角色 |
| SystemRole | BTASystem, InvoiceOCR, LoanChecker | 系统角色 |
| ExternalRole | Vendor, TravelPlatform | 外部角色 |

| Object 类型 | 示例 | 说明 |
|-------------|------|------|
| Document | Invoice, Contract, Application | 单据类 |
| Amount | Budget, Expense, LoanAmount | 金额类 |
| Status | ApprovalStatus, ProcessState | 状态类 |

---

## ⚖️ 本体构建物理定律

### 第一定律：资源被动律

```
Object ≠ Subject
```

单据、凭证等资源类对象**永远是被动的**。它们只能拥有"状态"，不能拥有"动作"。

```
❌ 错误: Subject=Invoice, Verb=Upload
✅ 正确: Subject=Employee, Verb=Upload, Object=Invoice
```

### 第二定律：逻辑归属律

```
Action ∈ Agent
```

所有 Action 必须挂载在 Role (人) 或 System (系统) 下。找不到执行者说明信息不完整。

```
❌ 错误: Action 无明确执行者
✅ 正确: 回溯上下文，补全 Subject
```

---

## 📋 提取规则

### 规则 1: 从角色剧本映射

```markdown
### [角色: FinanceSpecialist]
- **动作**: 核对申请金额
- **对象**: 邮件前置审批中的金额
```

**提取结果**:
```json
{
  "Subject": "FinanceSpecialist",
  "Verb": "核对 (Verify)",
  "Object": "申请金额 (Amount)"
}
```

### 规则 2: 处理条件逻辑

```markdown
### [角色: System (LoanChecker)]
- **动作**: 检查未还借款
- **规则**: IF 存在未归还借款 THEN 禁止发起新借款
```

**提取结果**:
```json
{
  "Subject": "LoanChecker",
  "Verb": "检查 (Check)",
  "Object": "未还借款 (OutstandingLoan)",
  "Condition": "存在未归还借款",
  "Effect": "禁止发起新借款"
}
```

### 规则 3: 动作标准化

| 原文动作 | 标准化 Verb | 英文 |
|----------|-------------|------|
| 上传、提交 | 提交 | Submit |
| 核对、检查、审核 | 审核 | Verify |
| 通过、同意、批准 | 批准 | Approve |
| 退回、驳回、拒绝 | 驳回 | Reject |
| 挂起、暂停 | 挂起 | Suspend |
| 核减、修改金额 | 核减 | AuditCut |

---

## 📐 输出格式

### 剧本化 + SVO 对照模式

在每个角色-动作描述下方添加 SVO 对照表：

```markdown
### [角色: FinanceSpecialist]
- **动作**: 核对申请金额
- **对象**: 邮件前置审批中的金额
- **目的**: 确认申请金额与前置审批一致

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | FinanceSpecialist | Verify | Amount | - | - |
```

### 汇总 SVO 表格

在文档末尾添加完整的 SVO 汇总：

```markdown
## SVO 汇总表

| # | Subject | Verb | Object | Condition | Effect |
|---|---------|------|--------|-----------|--------|
| 1 | Employee | Submit | LoanApplication | HasPreApproval | - |
| 2 | LoanChecker | Check | OutstandingLoan | - | BlockIfExists |
| 3 | FinanceSpecialist | Verify | Amount | - | - |
```

---

## 🧹 段落清理

### 清理原则

**核心规则**: 只保留包含 `> **🤖 角色视角还原**` 标记的段落块。

每个保留的段落块应包含：
1. 原文引用（时间戳 + 发言内容）
2. 角色视角还原内容
3. **新增**: SVO 对照表

### 保留条件

段落满足以下条件时保留：
- ✅ 包含 `> **🤖 角色视角还原**` 标记

### 过滤条件

段落满足以下条件时过滤：
- ❌ 标记为 `> \`[--]\`` 的调研过渡/噪音段落
- ❌ 无角色视角还原的对话

---

## ⚠️ 常见陷阱

### 陷阱 1: 错误的 Subject

```
❌ 错误: Subject=申请单, Verb=被提交
✅ 正确: Subject=Employee, Verb=Submit, Object=申请单
```

### 陷阱 2: 遗漏条件

```
❌ 错误: 只记录动作，忽略触发条件
✅ 正确: 从 "IF...THEN" / "触发条件:" 中提取 Condition/Effect
```

### 陷阱 3: 动作粒度不当

```
❌ 错误: Verb="处理报销" (太粗)
✅ 正确: 拆分为多个 SVO: 审核发票、核对金额、批准报销
```

---

## 📚 参考资源

| 文档 | 内容 | 何时加载 |
|------|------|----------|
| [svo-extraction-rules.md](./references/svo-extraction-rules.md) | SVO 提取详细规则 | 遇到复杂场景时 |
| [physical-laws.md](./references/physical-laws.md) | 本体构建物理定律 | 校验 SVO 正确性时 |

---

## ✅ 质量检查

完成提取后自检:

- [ ] 每个 SVO 的 Subject 都是 Agent（人/系统），不是资源
- [ ] 动作已标准化（使用规范 Verb）
- [ ] 条件逻辑已完整提取（Condition + Effect）
- [ ] 无关段落已清理
- [ ] 输出格式符合规范（剧本 + SVO 对照）

---

## 🔗 上下阶段

**上一阶段**: `svo-role-normalizer` - 角色视角还原  
**下一阶段**: 本体映射 (Ontology Mapping) - 将 SVO 映射到 Excel/Schema
