# 示例 SVO 输入

> 阶段二 SVO Extractor 的输出，作为阶段三 Ontology Mapper 的输入

---

## SVO 汇总表

| # | Subject | Verb | Object | Condition | Effect |
|---|---------|------|--------|-----------|--------|
| 1 | Employee | Submit | LoanApplication | HasPreApproval | - |
| 2 | LoanChecker | Check | OutstandingLoan | - | BlockIfExists |
| 3 | FinanceSpecialist | Verify | Amount | - | - |
| 4 | FinanceSpecialist | AuditCut | Amount | AmountError | ContinueProcess |
| 5 | FinanceSpecialist | Return | Application | MissingAttachment | BackToApplicant |
| 6 | FinanceSpecialist | Reject | Application | InvoiceTypeError | RestartFlow |
| 7 | FinanceSpecialist | Suspend | Application | AmountSuspicious | SendNotification |
| 8 | Approver | Approve | Application | - | - |
| 9 | InvoiceOCR | Verify | Invoice | - | - |

---

## 阶段二输出的剧本 + SVO 对照

### [角色: Employee]
- **动作**: 发起借款申请
- **前置条件**: 已完成邮件前置审批

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | Employee | Submit | LoanApplication | HasPreApproval | - |

---

### [角色: System (LoanChecker)]
- **动作**: 检查未还借款
- **规则**: IF 存在未归还借款 THEN 禁止发起新借款

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | LoanChecker | Check | OutstandingLoan | - | BlockIfExists |

---

### [角色: FinanceSpecialist]
- **动作**: 核对申请金额
- **对象**: 邮件前置审批中的金额

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | FinanceSpecialist | Verify | Amount | - | - |

---

### [角色: FinanceSpecialist]
- **动作**: 核减金额
- **触发条件**: 金额有问题
- **状态流转**: 修改金额，流程继续

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | FinanceSpecialist | AuditCut | Amount | AmountError | ContinueProcess |
