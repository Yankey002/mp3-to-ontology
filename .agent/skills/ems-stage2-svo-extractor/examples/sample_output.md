# 示例输出 - 阶段二输出（清洗后剧本 + SVO 对照）

> 基于 sample_input.md 的 SVO 提取结果
> 格式: 只保留有 `> **🤖 角色视角还原**` 的段落，并在下方添加 SVO 对照

---

### 【李燕楠（财务专员）】

**[20:51]** 我就看了他申请的金额跟邮件的那个前置审批是不是啊？

> **🤖 角色视角还原**
>
> **[角色: FinanceSpecialist]**
> - **动作**: 核对金额一致性
> - **对象**: 申请金额 vs 前置审批金额

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | FinanceSpecialist | VerifyAmount | Amount | AppliedAmount vs PreApproval | - |

---

### 【李燕楠（财务专员）】

**[20:58]** 因为系统都设置好了，如果他有借款没有归还，他不能再借钱，这些我都不用看了。

> **🤖 角色视角还原**
>
> **[角色: System (LoanChecker)]**
> - **动作**: 检查未还借款
> - **规则**: IF 存在未归还借款 THEN 禁止发起新借款
> - **备注**: 财务无需人工检查 ("我都不用看了")

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | LoanChecker | Check | OutstandingLoan | HasOutstandingLoan | BlockNewLoan |

---

### 【李燕楠（财务专员）】

**[15:12]** 不是你就是说那个嗯相相当于借款操作呢...我可以给你退回补附件，

> **🤖 角色视角还原**
>
> **[角色: FinanceSpecialist]**
> - **动作 1**: 通过 (Approve)
> - **条件**: 没问题
>
> - **动作 2**: 核减 (AuditCut)
> - **条件**: 金额有问题
>
> - **动作 3**: 驳回/打回 (Reject)
> - **条件**: 完全有问题
>
> - **动作 4**: 退回补附件 (ReturnForInfo)
> - **条件**: 缺一些附件

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | FinanceSpecialist | Approve | LoanApplication | NoIssue | Approved |
> | FinanceSpecialist | AuditCut | Amount | AmountIssue | AmountModified |
> | FinanceSpecialist | Reject | LoanApplication | CriticalIssue | RestartProcess |
> | FinanceSpecialist | ReturnForInfo | LoanApplication | MissingAttachment | SkipLeaderReapproval |

---

## 📊 SVO 汇总表

| # | Subject | Verb | Object | Condition | Effect |
|---|---------|------|--------|-----------|--------|
| 1 | FinanceSpecialist | VerifyAmount | Amount | AppliedAmount vs PreApproval | - |
| 2 | LoanChecker | Check | OutstandingLoan | HasOutstandingLoan | BlockNewLoan |
| 3 | FinanceSpecialist | Approve | LoanApplication | NoIssue | Approved |
| 4 | FinanceSpecialist | AuditCut | Amount | AmountIssue | AmountModified |
| 5 | FinanceSpecialist | Reject | LoanApplication | CriticalIssue | RestartProcess |
| 6 | FinanceSpecialist | ReturnForInfo | LoanApplication | MissingAttachment | SkipLeaderReapproval |

---

## ⚖️ 物理定律校验

✅ 所有 Subject 均为 Agent（人/系统）  
✅ 无资源类对象作为 Subject
