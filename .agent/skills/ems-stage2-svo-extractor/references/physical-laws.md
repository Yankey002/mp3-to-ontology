# 本体构建物理定律

> 本体构建中必须遵守的基本规则，确保逻辑正确性

## 核心定律

### 第一定律：资源被动律 (Passive Resource Law)

```
Object ≠ Subject
```

**定义**: 单据、凭证、文档等资源类对象永远是被动的。它们只能拥有"状态"，不能拥有"动作"。

**原理**: 在现实世界中，发票不能自己"上传"，合同不能自己"签署"。一定有一个执行者（人或系统）在操作这些资源。

**违规示例**:
```
❌ {Subject: Invoice, Verb: Upload, Object: System}
❌ {Subject: Application, Verb: Submit, Object: Approver}
```

**修正方法**:
```
✅ {Subject: Employee, Verb: Upload, Object: Invoice}
✅ {Subject: Applicant, Verb: Submit, Object: Application}
```

**资源类对象列表**:
- Document 类: Invoice, Contract, Application, Receipt
- Evidence 类: Photo, Certificate, Proof
- Data 类: Amount, Budget, Report

---

### 第二定律：逻辑归属律 (Action Attribution Law)

```
Action ∈ Agent
```

**定义**: 所有的 Action 必须挂载在 Role (人) 或 System (系统) 下。如果找不到执行者，说明提取的信息是不完整的，需要回溯上下文补全。

**原理**: 每个动作都有一个明确的发起者。这是因果关系的基本要求。

**违规示例**:
```
❌ {Subject: ?, Verb: Approve, Object: Application}
❌ {Subject: "有人", Verb: Check, Object: Invoice}
```

**修正方法**:
1. 回溯访谈上下文
2. 根据职责推断角色
3. 明确系统/人工区分

```
✅ {Subject: Manager, Verb: Approve, Object: Application}
✅ {Subject: FinanceSpecialist, Verb: Check, Object: Invoice}
```

---

## 推论

### 推论 1: 状态归属

资源只能拥有"状态"而非"动作"：

```
Invoice.states = [Uploaded, Verified, Approved]  ✅
Invoice.actions = [Upload, Verify]               ❌
```

### 推论 2: 动作目标

动作必须有明确的受动对象（Object）：

```
{Subject: Employee, Verb: Submit}                 ❌ 缺少 Object
{Subject: Employee, Verb: Submit, Object: Application}  ✅
```

### 推论 3: 系统自动化识别

当描述中出现以下词汇时，Subject 应归类为系统角色：

| 信号词 | 表明 |
|--------|------|
| "系统自动"、"自动" | 系统执行 |
| "不需要人工" | 系统执行 |
| "设置好了" | 系统规则 |
| "拦截"、"禁止" | 系统控制 |

---

## 校验清单

使用此清单验证每个 SVO：

- [ ] Subject 是 Agent（人/系统），不是资源
- [ ] Verb 是具体动作，不是模糊描述
- [ ] Object 是受动对象，已正确分类
- [ ] 条件逻辑（如有）已完整提取
- [ ] 系统/人工操作已正确区分
