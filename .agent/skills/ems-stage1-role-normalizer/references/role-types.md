# 角色类型定义

## 人员角色 (HumanRole)

执行人工操作的员工。

| 角色 | 英文名 | 职责 |
|------|--------|------|
| 员工 | Employee | 发起申请、填写表单、上传附件 |
| 财务专员 | FinanceSpecialist | 审核单据、核对金额、处理退回 |
| 审批人 | Approver | 审批流程节点 |
| 部门经理 | DepartmentManager | 部门级审批 |
| 项目经理 | ProjectManager | 项目预算审批 |
| 行政专员 | AdminSpecialist | 行政相关审核 |

## 系统角色 (SystemRole)

自动执行操作的系统组件。

| 角色 | 英文名 | 功能 |
|------|--------|------|
| BTA系统 | BTASystem | 差旅申请流程控制 |
| CAA系统 | CAASystem | 备用金/借款流程控制 |
| 发票OCR | InvoiceOCR | 自动识别发票内容 |
| 预算检查器 | BudgetChecker | 自动检查预算余额 |
| 借款检查器 | LoanChecker | 检查未还借款 |
| 通知服务 | NotificationService | 发送消息/微信通知 |

## 外部角色 (ExternalRole)

流程外的参与方。

| 角色 | 英文名 | 描述 |
|------|--------|------|
| 供应商 | Vendor | 提供服务或商品 |
| 商旅平台 | TravelPlatform | 携程等订票平台 |
| 客户 | Customer | 外部客户 |

## 政策/规则角色 (PolicyRole)

约束行为的规则来源。

| 角色 | 英文名 | 描述 |
|------|--------|------|
| 行政政策 | AdminPolicy | 行政部门制定的规则 |
| 财务政策 | FinancePolicy | 财务部门制定的规则 |
| 项目政策 | ProjectPolicy | 项目级别的限制 |
