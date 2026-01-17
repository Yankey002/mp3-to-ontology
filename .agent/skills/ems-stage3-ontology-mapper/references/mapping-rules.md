# SVO → 本体映射规则

---

## 1. Subject 映射规则

### 1.1 HumanRole 合并

**规则**: 所有人员角色合并为单一 `Employee` 对象，通过 `role_tags` 区分。

| SVO Subject | role_tags 值 |
|-------------|--------------|
| Employee | General_User |
| Approver | Approver |
| FinanceSpecialist | Finance_Specialist |
| Cashier | Cashier |
| ProjectManager | Project_Manager |

**输出示例**:
```json
{
  "object_type": "Employee",
  "display_name": "员工",
  "properties": [
    {"name": "employee_id", "type": "String", "description": "工号 (PK)"},
    {"name": "role_tags", "type": "List<String>", 
     "description": "['General_User', 'Approver', 'Finance_Specialist', 'Cashier', 'Project_Manager']"}
  ]
}
```

### 1.2 SystemRole 独立

**规则**: 系统角色保持独立对象，category 设为 "System"。

| SVO Subject | object_type | category |
|-------------|-------------|----------|
| InvoiceOCR | InvoiceOCR | System |
| LoanChecker | LoanChecker | System |
| BudgetController | BudgetController | System |

---

## 2. Object 映射规则

### 2.1 Document 类 (单据)

**识别信号**: Application, Form, Order, Request

**必须包含**:
- `lifecycle` 数组 (状态流转)
- `status` 属性

| SVO Object | object_type | lifecycle |
|------------|-------------|-----------|
| LoanApplication | CAA_Application | ["Draft", "Pending", "Approved"] |
| BTAForm | BTA_Application | ["Draft", "Approved", "Archived"] |

### 2.2 Evidence 类 (凭证)

**识别信号**: Invoice, Receipt, Contract, Attachment, Approval

**特征**:
- 可独立验证
- 通常被 Document 引用

### 2.3 MasterData 类 (主数据)

**识别信号**: Project, Department, Customer, Vendor

**特征**:
- 跨流程复用
- 变化频率低
- 被多个 Document 引用

### 2.4 Amount/Status 类 (嵌入属性)

**规则**: 金额、状态等抽象概念不单独建对象，嵌入到对应对象的 properties。

```
SVO: FinanceSpecialist → Verify → Amount
↓
嵌入到 CAA_Application.properties:
{"name": "approved_amount", "type": "Double", "description": "核定金额"}
```

---

## 3. Verb 映射规则

### 3.1 标准化动词

| 原始 Verb | 标准化 | action_type |
|-----------|--------|-------------|
| 提交、发起、创建 | Submit | submit_xxx |
| 审核、核对、检查 | Verify | verify_xxx |
| 通过、批准、同意 | Approve | approve_xxx |
| 驳回、拒绝、退回 | Reject | reject_xxx |
| 核减、修改金额 | AuditCut | audit_cut_xxx |
| 挂起、暂停 | Suspend | suspend_xxx |

### 3.2 生成 action_types

```
SVO: Employee → Submit → BTA_Application
↓
{
  "action_type": "submit_bta",
  "display_name": "提交BTA",
  "performed_by": "Employee (role_tags: General_User)",
  "inputs": ["BTA_Application"]
}
```

---

## 4. Condition/Effect 映射规则

### 4.1 识别模式

| SVO 字段 | 识别信号 | 映射目标 |
|----------|----------|----------|
| Condition | IF, 当, 如果, 存在 | logic_rules.logic_expression |
| Effect | THEN, 则, 禁止, 允许 | logic_rules.on_violation |

### 4.2 生成 logic_rules

```
SVO: 
  Condition: "存在未归还借款"
  Effect: "禁止发起新借款"
↓
{
  "rule_id": "rule_outstanding_loan_block",
  "display_name": "未还借款拦截",
  "logic_expression": "IF (outstanding_loan > 0) THEN BLOCK",
  "severity": "high",
  "type": "validation",
  "on_violation": "BLOCK"
}
```

### 4.3 Severity 判断

| 关键词 | severity |
|--------|----------|
| 必须、禁止、阻断、拒绝 | high |
| 应该、建议、警告 | medium |
| 可选、推荐 | low |

---

## 5. 关系映射规则

### 5.1 从 SVO 推断关系

| SVO 模式 | 关系类型 | relationship_notes |
|----------|----------|-------------------|
| A → Submit → B | SUBMITTED_BY | 【B】由【A】发起 |
| A → Approve → B | APPROVED_BY | 【B】由【A】审批 |
| B → BelongsTo → A | BELONGS_TO | 【B】关联至【A】 |
| A → Contains → B | CONTAINS | 【A】包含【B】 |

### 5.2 生成 relationship_notes

合并同一对象的所有关系为自然语言描述：

```
relationships: [SUBMITTED_BY(Employee), BELONGS_TO(Project), CONTAINS(Expense_Line)]
↓
"relationship_notes": "【BTA申请单】由【员工】发起；关联至【项目】；包含多个【费用明细行】。"
```

---

## 6. 属性推断规则

### 6.1 从 SVO Object 推断

| Object 类型 | 推断属性 |
|-------------|----------|
| Application | id, status, create_time, applicant_id |
| Invoice | invoice_type, amount, invoice_date |
| Project | project_code, project_name, budget |

### 6.2 从原始剧本补充

扫描阶段一/二的剧本文本，提取提到的字段：

```
原文: "预估金额"、"出差目的"、"项目编码"
↓
properties: [
  {"name": "estimated_amount", "type": "Double"},
  {"name": "trip_purpose", "type": "String"},
  {"name": "project_code", "type": "String", "is_foreign_key": true}
]
```
