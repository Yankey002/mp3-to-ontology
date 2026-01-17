# SVO 提取详细规则

> 本文档提供 SVO 提取的详细规则和复杂场景处理指南

## 1. 基础提取规则

### 1.1 从角色剧本映射

```
输入格式:
### [角色: RoleName]
- **动作**: ActionDescription
- **对象**: ObjectDescription

映射规则:
Subject = RoleName
Verb = ActionDescription (需标准化)
Object = ObjectDescription (需分类)
```

### 1.2 动作标准化映射表

| 原文描述 | 标准 Verb | 英文 | 类别 |
|----------|-----------|------|------|
| 上传、提交、发起 | Submit | Submit | 创建 |
| 审核、核对、检查、验证 | Verify | Verify | 审核 |
| 通过、同意、批准、审批 | Approve | Approve | 批准 |
| 退回、驳回、拒绝 | Reject | Reject | 拒绝 |
| 挂起、暂停、冻结 | Suspend | Suspend | 挂起 |
| 核减、修改金额、调整 | AuditCut | AuditCut | 修改 |
| 转发、转交、移交 | Transfer | Transfer | 流转 |
| 通知、提醒、发送消息 | Notify | Notify | 通知 |

### 1.3 对象分类规则

| 对象类型 | 识别特征 | 示例 |
|----------|----------|------|
| Document | 单、表、凭证、发票 | Application, Invoice, Contract |
| Amount | 金额、费用、预算 | Amount, Budget, Expense |
| Status | 状态、进度 | ApprovalStatus, ProcessState |
| Person | 人员、角色相关 | Applicant, Approver |

---

## 2. 条件逻辑提取

### 2.1 IF-THEN 模式

```
输入:
规则: IF 存在未归还借款 THEN 禁止发起新借款

提取:
Condition = "存在未归还借款" → HasOutstandingLoan
Effect = "禁止发起新借款" → BlockNewLoan
```

### 2.2 触发条件模式

```
输入:
触发条件: 缺少发票/合同

提取:
Condition = "缺少发票/合同" → MissingAttachment
```

### 2.3 状态流转模式

```
输入:
状态流转: 流程回到申请人

提取:
Effect = "流程回到申请人" → ReturnToApplicant
```

---

## 3. 复杂场景处理

### 3.1 多动作拆分

当一个角色块包含多个动作时，拆分为多个 SVO：

```
输入:
### [角色: FinanceSpecialist]
- **动作**: 核对金额并检查发票

拆分为:
SVO-1: {Subject: FinanceSpecialist, Verb: Verify, Object: Amount}
SVO-2: {Subject: FinanceSpecialist, Verb: Check, Object: Invoice}
```

### 3.2 隐式对象推断

当对象未明确时，从上下文推断：

```
输入:
### [角色: Approver]
- **动作**: 批准

推断:
Object = Application (从流程上下文推断)
```

### 3.3 系统角色识别

识别系统子模块并命名：

| 描述 | 系统角色名 |
|------|-----------|
| 借款检查 | LoanChecker |
| 发票识别 | InvoiceOCR |
| 预算控制 | BudgetController |
| 自动通知 | NotificationService |

---

## 4. 输出格式规范

### 4.1 单个 SVO 表格

```markdown
> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | RoleName | VerbName | ObjectName | ConditionName | EffectName |
```

### 4.2 汇总表格格式

```markdown
## SVO 汇总表

| # | Subject | Verb | Object | Condition | Effect |
|---|---------|------|--------|-----------|--------|
| 1 | ... | ... | ... | ... | ... |
```

---

## 5. 常见错误修正

| 错误类型 | 错误示例 | 修正方法 |
|----------|----------|----------|
| Subject 是资源 | Subject=Invoice | 找到真正的执行者 |
| Verb 太笼统 | Verb=处理 | 细化为具体动作 |
| 遗漏 Condition | 忽略 "如果..." | 提取条件逻辑 |
| Object 模糊 | Object=这个 | 从上下文推断具体对象 |
