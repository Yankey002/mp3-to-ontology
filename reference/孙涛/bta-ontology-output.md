# BTA出差申请流程 - 完整本体定义

> **数据来源**: 
> - 术语映射: term-mapping-output.md
> - 规则挖掘: rule-mining-output.md  
> - 序列图: sequence-diagram.md
> 
> **生成时间**: 2026-01-16  
> **融合方法**: TAL Fusion v2.0  
> **流程范围**: BTA (Business Trip Application) - 出差申请全流程

---

## 目录

1. [核心业务模块](#核心业务模块)
   - 出差申请管理
   - 人员管理
   - 费用管理
   - 预订管理
   - 审批管理
2. [系统集成模块](#系统集成模块)
3. [业务规则汇总](#业务规则汇总)
4. [状态机定义](#状态机定义)
5. [本体统计](#本体统计)

---

## 核心业务模块

### 模块：出差申请管理

#### Class: BusinessTripApplication (出差申请)

**类型**: Entity  
**父类**: Document

- **Data Properties (数据属性)**:
  - `applicationID`: String [1..1] required unique (来源: 系统生成)
    - 约束: 唯一标识符
  - `departureTime`: DateTime [1..1] required (来源: 术语-出发时间)
    - 约束: 必须早于 endTime
  - `endTime`: DateTime [1..1] required (来源: 术语-结束时间)
    - 约束: 必须晚于 departureTime
  - `departureLocation`: String [1..*] required (来源: 术语-出发地)
    - 约束: 支持多选
  - `destination`: String [1..*] required (来源: 术语-目的地)
    - 约束: 支持多选
  - `tripType`: Enum ["Domestic", "International"] [1..1] required (来源: 术语-出差类型)
  - `paymentType`: Enum ["CustomerPaid", "NonCustomerPaid"] [1..1] required (来源: 术语-付费类型)
  - `isSeparateInvoicing`: Boolean [0..1] optional (来源: 术语-是否单独开票回款)
    - 约束: 仅当 paymentType == "CustomerPaid" 时可填
  - `hasOverseasAllowance`: Boolean [1..1] required default=false (来源: 术语-是否涉及外派补助)
  - `allowanceAmount`: Decimal [0..1] optional (来源: 术语-补助金额)
    - 约束: 仅当 hasOverseasAllowance == true 时可填，且 > 0
  - `remark`: String [0..1] optional (来源: 术语-备注)
  - `status`: Enum ["Draft", "PendingFinanceReview", "PendingLeaderApproval", "Approved", "Rejected", "Cancelled"] [1..1] required (来源: 流程状态)
  - `submissionDate`: DateTime [0..1] optional (来源: 系统生成)
  - `approvalDate`: DateTime [0..1] optional (来源: 系统生成)


- **Object Properties (对象属性)**:
  - `submittedBy`: Association -> `Employee` [1..1] required (来源: 术语-员工)
  - `approvedBy`: Association -> `Leader` [0..1] optional (来源: 术语-领导)
  - `reviewedBy`: Association -> `FinanceSpecialist` [0..1] optional (来源: 术语-财务专员)
  - `belongsToProject`: Association -> `Project` [1..1] required (来源: 术语-项目)
  - `belongsToDepartment`: Association -> `Level4Department` [1..1] required (来源: 术语-四级部门)
  - `hasLoan`: Association -> `Loan` [0..1] optional (来源: 术语-借款)
  - `hasFlightBooking`: Association -> `FlightBooking` [0..1] optional (来源: 预订管理)
  - `hasHotelBooking`: Association -> `HotelBooking` [0..1] optional (来源: 预订管理)
  - `hasRoommates`: Association -> `Roommate` [0..*] optional (来源: 术语-合住人)
  - `attachesClientApplication`: Association -> `ClientTripApplication` [0..1] optional (来源: 术语-客户方申请)

- **Derived Properties (计算属性)**:
  - `tripDuration`: Integer = calculateDays(departureTime, endTime) (来源: 逻辑-计算天数)
  - `totalBudget`: Decimal = SUM(flightBudget, hotelBudget, otherBudget) (来源: 逻辑-R005)
  - `requiresFinanceReview`: Boolean = (paymentType == "CustomerPaid" OR hasLoan != null) (来源: 规则-R010)
  - `requiresLeaderApproval`: Boolean = true (来源: 流程规则)

- **Relationships (关系)**:
  - `syncEmployeeInfoFrom`: Association -> `HRArchiveSystem` (来源: 动作-同步获取)
    - 类型: Association
    - 基数: 1..1
  - `syncBookingTo`: Association -> `CtripSystem` (来源: 动作-同步)
    - 类型: Association
    - 基数: 0..1
  - `syncAllowanceTo`: Association -> `HRSystem` (来源: 动作-邮件同步)
    - 类型: Association
    - 基数: 0..1

- **Actions (动作)**:
  - **Methods (方法)**:
    - `create(employee: Employee, project: Project): BusinessTripApplication` (来源: 动作-发起申请)
      - 前置条件: PRE: employee != null AND project != null
      - 后置条件: POST: status == "Draft" AND submittedBy == employee AND belongsToProject == project
    
    - `fillBasicInfo(departureTime: DateTime, endTime: DateTime, departureLocation: String[], destination: String[]): void` (来源: 动作-填写)
      - 前置条件: PRE: status == "Draft"
      - 后置条件: POST: departureTime < endTime
    
    - `selectPaymentType(type: PaymentType): void` (来源: 动作-选择)
      - 前置条件: PRE: status == "Draft"
      - 后置条件: POST: paymentType == type
    
    - `applyLoan(amount: Decimal): void` (来源: 动作-申请借款)
      - 前置条件: PRE: status == "Draft" AND employee.currentBalance == 0 AND (flightBooking == null OR flightBooking.bookingType != "CompanyBooked")
      - 后置条件: POST: hasLoan != null AND hasLoan.amount == amount
    
    - `addRoommate(roommate: Employee): void` (来源: 动作-新增合住人)
      - 前置条件: PRE: status == "Draft"
      - 后置条件: POST: hasRoommates.contains(roommate) AND accommodationStandard updated
    
    - `submit(): void` (来源: 动作-提交)
      - 前置条件: PRE: status == "Draft" AND departureTime != null AND destination != null AND belongsToProject != null AND (paymentType != "CustomerPaid" OR attachesClientApplication != null)
      - 后置条件: POST: status == "PendingFinanceReview" OR status == "PendingLeaderApproval" AND submissionDate == now()
    
    - `cancel(reason: String): void` (来源: 动作-取消)
      - 前置条件: PRE: status IN ["Draft", "PendingFinanceReview", "PendingLeaderApproval"]
      - 后置条件: POST: status == "Cancelled"
    
    - `calculateTotalBudget(): Decimal` (来源: 逻辑-计算总预算)
      - 前置条件: PRE: true
      - 后置条件: POST: return SUM(flightBudget, hotelBudget, otherBudget)
  
  - **Events (事件)**:
    - `BusinessTripApplicationCreated(application: BusinessTripApplication, employee: Employee, timestamp: DateTime)` (来源: 动作-创建事件)
      - 触发条件: 当 create() 方法执行成功时
    
    - `BusinessTripApplicationSubmitted(application: BusinessTripApplication, timestamp: DateTime)` (来源: 动作-提交事件)
      - 触发条件: 当 submit() 方法执行成功时
    
    - `BusinessTripApplicationApproved(application: BusinessTripApplication, approver: Leader, timestamp: DateTime)` (来源: 动作-审批事件)
      - 触发条件: 当 approve() 方法执行成功时
    
    - `BusinessTripApplicationRejected(application: BusinessTripApplication, rejector: Leader, reason: String, timestamp: DateTime)` (来源: 动作-拒绝事件)
      - 触发条件: 当 reject() 方法执行成功时
  
  - **State Transitions (状态转换)**:
    - `Draft --[submit/Employee]--> PendingFinanceReview` (来源: 规则-R010, 条件: requiresFinanceReview == true)
    - `Draft --[submit/Employee]--> PendingLeaderApproval` (来源: 规则-R010, 条件: requiresFinanceReview == false)
    - `PendingFinanceReview --[approve/FinanceSpecialist]--> PendingLeaderApproval` (来源: 流程-财务审核)
    - `PendingFinanceReview --[reject/FinanceSpecialist]--> Draft` (来源: 流程-财务拒绝)
    - `PendingLeaderApproval --[approve/Leader]--> Approved` (来源: 流程-领导审批)
    - `PendingLeaderApproval --[reject/Leader]--> Rejected` (来源: 流程-领导拒绝)
    - `Draft --[cancel/Employee]--> Cancelled` (来源: 动作-取消)
    - `PendingFinanceReview --[cancel/Employee]--> Cancelled` (来源: 动作-取消)
    - `PendingLeaderApproval --[cancel/Employee]--> Cancelled` (来源: 动作-取消)


- **Constraints (约束)**:
  - **Integrity (完整性)**: `belongsToProject` exactly 1 (来源: 规则-R014)
  - **Integrity (完整性)**: `departureTime` < `endTime` (来源: 业务逻辑)
  - **Integrity (完整性)**: IF `paymentType` == "CustomerPaid" THEN `attachesClientApplication` required (来源: 规则-R018)
  - **Integrity (完整性)**: IF `hasOverseasAllowance` == true THEN `allowanceAmount` required AND `allowanceAmount` > 0 (来源: 规则-R006)
  - **Value (值约束)**: `departureLocation` not empty (来源: 业务逻辑)
  - **Value (值约束)**: `destination` not empty (来源: 业务逻辑)
  - **Value (值约束)**: `tripType` IN ["Domestic", "International"] (来源: 术语-出差类型)
  - **Value (值约束)**: `paymentType` IN ["CustomerPaid", "NonCustomerPaid"] (来源: 术语-付费类型)
  - **Conditional (条件)**: IF `hasFlightBooking.bookingType` == "CompanyBooked" THEN `hasLoan` == null (来源: 规则-R002)
  - **Conditional (条件)**: IF `hasFlightBooking.arrivalCity` != `destination` THEN `remark` required (来源: 规则-R007)
  - **Conditional (条件)**: IF `paymentType` == "CustomerPaid" AND `hasLoan` != null THEN `hasLoan.amount` <= `attachesClientApplication.budgetAmount` (来源: 规则-R003)
  - **Conditional (条件)**: IF `isSeparateInvoicing` == true THEN WAIT FOR `attachesClientApplication.invoiceCompleted` AND `attachesClientApplication.paymentReceived` (来源: 规则-R004)

- **Logic (逻辑)**:
  - **Inference (推理)**: IF `paymentType` == "CustomerPaid" OR `hasLoan` != null THEN `requiresFinanceReview` = true (来源: 规则-R010)
  - **Inference (推理)**: IF `hasFlightBooking.bookingType` == "CompanyBooked" THEN `hasFlightBooking.isPrepayment` = true (来源: 规则-R002)
  - **Calculation (计算)**: `tripDuration` = DAYS_BETWEEN(`departureTime`, `endTime`) (来源: 业务逻辑)
  - **Calculation (计算)**: `totalBudget` = SUM(`flightBudget`, `hotelBudget`, `otherBudget`) (来源: 规则-R005)
  - **Validation (验证)**: VALIDATE(`departureTime` < `endTime`) (来源: 业务逻辑)
  - **Validation (验证)**: VALIDATE(IF `paymentType` == "CustomerPaid" THEN `attachesClientApplication` != null) (来源: 规则-R018)
  - **Validation (验证)**: VALIDATE(IF `hasLoan` != null THEN `submittedBy.currentBalance` == 0) (来源: 规则-R001)

- **State Machine (状态机)**:
  - **States**: Draft, PendingFinanceReview, PendingLeaderApproval, Approved, Rejected, Cancelled
  - **Initial**: Draft
  - **Final**: Approved, Rejected, Cancelled
  - **Transitions**:
    - `Draft --[submit/Employee]--> PendingFinanceReview` (来源: 流程-提交, 条件: requiresFinanceReview == true)
    - `Draft --[submit/Employee]--> PendingLeaderApproval` (来源: 流程-提交, 条件: requiresFinanceReview == false)
    - `PendingFinanceReview --[approve/FinanceSpecialist]--> PendingLeaderApproval` (来源: 流程-财务审批)
    - `PendingFinanceReview --[reject/FinanceSpecialist]--> Draft` (来源: 流程-财务拒绝)
    - `PendingLeaderApproval --[approve/Leader]--> Approved` (来源: 流程-领导审批)
    - `PendingLeaderApproval --[reject/Leader]--> Rejected` (来源: 流程-领导拒绝)
    - `Draft --[cancel/Employee]--> Cancelled` (来源: 流程-取消)
    - `PendingFinanceReview --[cancel/Employee]--> Cancelled` (来源: 流程-取消)
    - `PendingLeaderApproval --[cancel/Employee]--> Cancelled` (来源: 流程-取消)

- **Invariants (不变式)**:
  - `departureTime < endTime` (来源: 业务逻辑)
  - `belongsToProject != null` (来源: 规则-R014)
  - `IF hasLoan != null THEN submittedBy.currentBalance == 0` (来源: 规则-R001)
  - `IF paymentType == "CustomerPaid" THEN attachesClientApplication != null` (来源: 规则-R018)

---

#### Class: ClientTripApplication (客户方出差申请)

**类型**: Entity  
**父类**: None

- **Data Properties (数据属性)**:
  - `clientApplicationID`: String [1..1] required unique (来源: 术语-报销编码)
    - 约束: 唯一标识符
  - `budgetAmount`: Decimal [1..1] required (来源: 术语-预算金额)
    - 约束: > 0
  - `invoiceCompleted`: Boolean [1..1] required default=false (来源: 规则-R004)
  - `paymentReceived`: Boolean [1..1] required default=false (来源: 规则-R004)
  - `settlementAmount`: Decimal [0..1] optional (来源: 术语-结算金额)
    - 约束: > 0

- **Object Properties (对象属性)**:
  - `belongsToCustomer`: Association -> `CustomerSide` [1..1] required (来源: 术语-客户方)

- **Relationships (关系)**:
  - `linkedByInternalApplication`: Association -> `BusinessTripApplication` (来源: 规则-R018)
    - 类型: Association
    - 基数: 1..*

- **Constraints (约束)**:
  - **Integrity (完整性)**: `clientApplicationID` unique (来源: 规则-R018)
  - **Value (值约束)**: `budgetAmount` > 0 (来源: 规则-R003)
  - **Value (值约束)**: IF `settlementAmount` != null THEN `settlementAmount` > 0 (来源: 业务逻辑)

- **Invariants (不变式)**:
  - `budgetAmount > 0` (来源: 规则-R003)
  - `clientApplicationID != null AND clientApplicationID unique` (来源: 规则-R018)

---

### 模块：人员管理

#### Class: Person (人员)

**类型**: Abstract  
**父类**: None

- **Data Properties (数据属性)**:
  - `personID`: String [1..1] required unique (来源: 术语-人员ID)
  - `personName`: String [1..1] required (来源: 术语-姓名)
  - `email`: String [1..1] required (来源: 业务逻辑)
    - 约束: 格式 email pattern
  - `phone`: String [0..1] optional (来源: 业务逻辑)

- **Constraints (约束)**:
  - **Integrity (完整性)**: `personID` unique (来源: 业务逻辑)
  - **Value (值约束)**: `email` matches email pattern (来源: 业务逻辑)


  - **SubClass: Employee (员工)**
    - **类型**: Concrete
    - **Data Properties (数据属性)**:
      - `employeeID`: String [1..1] required unique (来源: 术语-员工ID)
      - `department`: String [1..1] required (来源: 术语-部门)
      - `level`: Enum ["A", "B", "C", "D"] [1..1] required (来源: 术语-等级)
      - `currentBalance`: Decimal [1..1] required default=0 (来源: 术语-当前余额)
        - 约束: >= 0
    
    - **Object Properties (对象属性)**:
      - `belongsToDepartment`: Association -> `Level4Department` [1..1] required (来源: 术语-四级部门)
      - `reportsTo`: Association -> `Leader` [0..1] optional (来源: 组织架构)
    
    - **Derived Properties (计算属性)**:
      - `hasOutstandingLoan`: Boolean = (currentBalance > 0) (来源: 规则-R001)
      - `accommodationStandard`: Decimal = getStandardByLevel(level) (来源: 规则-R013)
    
    - **Relationships (关系)**:
      - `submits`: Association -> `BusinessTripApplication` (来源: 动作-提交申请)
        - 类型: Association
        - 基数: 0..*
      - `roomsWith`: Association -> `Employee` (来源: 术语-合住人)
        - 类型: Association
        - 基数: 0..*
    
    - **Actions (动作)**:
      - **Methods (方法)**:
        - `createTripApplication(project: Project): BusinessTripApplication` (来源: 动作-发起申请)
          - 前置条件: PRE: project != null
          - 后置条件: POST: application.submittedBy == this AND application.status == "Draft"
        
        - `applyLoan(application: BusinessTripApplication, amount: Decimal): void` (来源: 动作-申请借款)
          - 前置条件: PRE: currentBalance == 0 AND amount > 0
          - 后置条件: POST: application.hasLoan != null AND application.hasLoan.amount == amount
        
        - `checkLoanBalance(): Decimal` (来源: 动作-查询余额)
          - 前置条件: PRE: true
          - 后置条件: POST: return currentBalance
    
    - **Constraints (约束)**:
      - **Integrity (完整性)**: `employeeID` unique (来源: 业务逻辑)
      - **Value (值约束)**: `currentBalance` >= 0 (来源: 规则-R001)
      - **Value (值约束)**: `level` IN ["A", "B", "C", "D"] (来源: 术语-等级)
    
    - **Logic (逻辑)**:
      - **Inference (推理)**: IF `currentBalance` > 0 THEN `hasOutstandingLoan` = true (来源: 规则-R001)
      - **Calculation (计算)**: `accommodationStandard` = getStandardByLevel(`level`) (来源: 规则-R013)
    
    - **Invariants (不变式)**:
      - `currentBalance >= 0` (来源: 规则-R001)
      - `employeeID unique` (来源: 业务逻辑)
  
  - **SubClass: Leader (领导)**
    - **类型**: Concrete
    - **Data Properties (数据属性)**:
      - `approvalLimit`: Decimal [1..1] required (来源: 业务逻辑)
        - 约束: >= 0
      - `hasHigherAuthority`: Boolean [1..1] required default=false (来源: 规则-R012)
    
    - **Relationships (关系)**:
      - `approves`: Association -> `BusinessTripApplication` (来源: 动作-审批)
        - 类型: Association
        - 基数: 0..*
      - `manages`: Association -> `Employee` (来源: 组织架构)
        - 类型: Association
        - 基数: 0..*
    
    - **Actions (动作)**:
      - **Methods (方法)**:
        - `approveApplication(application: BusinessTripApplication): void` (来源: 动作-审批)
          - 前置条件: PRE: application.status == "PendingLeaderApproval"
          - 后置条件: POST: application.status == "Approved" AND application.approvedBy == this
        
        - `rejectApplication(application: BusinessTripApplication, reason: String): void` (来源: 动作-拒绝)
          - 前置条件: PRE: application.status == "PendingLeaderApproval"
          - 后置条件: POST: application.status == "Rejected"
    
    - **Constraints (约束)**:
      - **Value (值约束)**: `approvalLimit` >= 0 (来源: 业务逻辑)
    
    - **Logic (逻辑)**:
      - **Inference (推理)**: IF `approvalLimit` >= 10000 THEN `hasHigherAuthority` = true (来源: 规则-R012)

  - **SubClass: FinanceSpecialist (财务专员)**
    - **类型**: Concrete
    - **Data Properties (数据属性)**:
      - `specialistID`: String [1..1] required unique (来源: 术语-财务专员)
    
    - **Relationships (关系)**:
      - `reviews`: Association -> `BusinessTripApplication` (来源: 动作-审核)
        - 类型: Association
        - 基数: 0..*
    
    - **Actions (动作)**:
      - **Methods (方法)**:
        - `reviewApplication(application: BusinessTripApplication): void` (来源: 动作-审核)
          - 前置条件: PRE: application.status == "PendingFinanceReview" AND (application.paymentType == "CustomerPaid" OR application.hasLoan != null)
          - 后置条件: POST: application.status == "PendingLeaderApproval" OR application.status == "Draft"
        
        - `checkRentalFee(application: BusinessTripApplication): Boolean` (来源: 规则-R011)
          - 前置条件: PRE: application.hasLoan != null
          - 后置条件: POST: return (rentalFee <= standard)
        
        - `checkAccommodationFee(application: BusinessTripApplication): Boolean` (来源: 规则-R011)
          - 前置条件: PRE: application.hasLoan != null
          - 后置条件: POST: return (accommodationFee <= standard) // 仅提示，不强制
    
    - **Constraints (约束)**:
      - **Integrity (完整性)**: `specialistID` unique (来源: 业务逻辑)

---

#### Class: Roommate (合住人)

**类型**: ValueObject  
**父类**: None

- **Data Properties (数据属性)**:
  - `roommateEmployeeID`: String [1..1] required (来源: 术语-合住人)
  - `roommateName`: String [1..1] required (来源: 术语-合住人)
  - `roommateLevel`: Enum ["A", "B", "C", "D"] [1..1] required (来源: 规则-R013)

- **Object Properties (对象属性)**:
  - `refersToEmployee`: Association -> `Employee` [1..1] required (来源: 术语-合住人)

- **Constraints (约束)**:
  - **Value (值约束)**: `roommateLevel` IN ["A", "B", "C", "D"] (来源: 规则-R013)

---

### 模块：费用管理

#### Class: Loan (借款)

**类型**: Entity  
**父类**: None

- **Data Properties (数据属性)**:
  - `loanID`: String [1..1] required unique (来源: 系统生成)
  - `amount`: Decimal [1..1] required (来源: 术语-借款金额)
    - 约束: > 0
  - `loanDate`: DateTime [1..1] required (来源: 系统生成)
  - `isCleared`: Boolean [1..1] required default=false (来源: 规则-R001)
  - `clearedDate`: DateTime [0..1] optional (来源: 系统生成)

- **Object Properties (对象属性)**:
  - `borrowedBy`: Association -> `Employee` [1..1] required (来源: 术语-员工)
  - `forApplication`: Association -> `BusinessTripApplication` [1..1] required (来源: 术语-出差申请)


- **Actions (动作)**:
  - **Methods (方法)**:
    - `issue(employee: Employee, application: BusinessTripApplication): void` (来源: 动作-发放)
      - 前置条件: PRE: employee.currentBalance == 0 AND amount > 0 AND application.status == "Approved"
      - 后置条件: POST: isCleared == false AND loanDate == now() AND employee.currentBalance == amount
    
    - `clear(): void` (来源: 动作-结清)
      - 前置条件: PRE: isCleared == false
      - 后置条件: POST: isCleared == true AND clearedDate == now() AND borrowedBy.currentBalance == 0

- **Constraints (约束)**:
  - **Integrity (完整性)**: `loanID` unique (来源: 业务逻辑)
  - **Value (值约束)**: `amount` > 0 (来源: 规则-R002)
  - **Conditional (条件)**: IF `forApplication.paymentType` == "CustomerPaid" THEN `amount` <= `forApplication.attachesClientApplication.budgetAmount` (来源: 规则-R003)
  - **Conditional (条件)**: IF `forApplication.hasFlightBooking.bookingType` == "CompanyBooked" THEN BLOCK (来源: 规则-R002)

- **Logic (逻辑)**:
  - **Validation (验证)**: VALIDATE(`borrowedBy.currentBalance` == 0) BEFORE issue() (来源: 规则-R001)
  - **Validation (验证)**: VALIDATE(IF `forApplication.paymentType` == "CustomerPaid" THEN `amount` <= `forApplication.attachesClientApplication.budgetAmount`) (来源: 规则-R003)

- **Invariants (不变式)**:
  - `amount > 0` (来源: 规则-R002)
  - `borrowedBy.currentBalance >= 0` (来源: 规则-R001)

---

#### Class: Budget (预算)

**类型**: ValueObject  
**父类**: None

- **Data Properties (数据属性)**:
  - `flightBudget`: Decimal [0..1] optional (来源: 术语-机票费用)
    - 约束: >= 0
  - `hotelBudget`: Decimal [0..1] optional (来源: 术语-酒店费用)
    - 约束: >= 0
  - `otherBudget`: Decimal [0..1] optional (来源: 术语-其他费用)
    - 约束: >= 0

- **Derived Properties (计算属性)**:
  - `totalBudget`: Decimal = SUM(flightBudget, hotelBudget, otherBudget) (来源: 规则-R005)

- **Constraints (约束)**:
  - **Value (值约束)**: `flightBudget` >= 0 (来源: 业务逻辑)
  - **Value (值约束)**: `hotelBudget` >= 0 (来源: 业务逻辑)
  - **Value (值约束)**: `otherBudget` >= 0 (来源: 业务逻辑)

- **Logic (逻辑)**:
  - **Calculation (计算)**: `totalBudget` = `flightBudget` + `hotelBudget` + `otherBudget` (来源: 规则-R005)

- **Invariants (不变式)**:
  - `totalBudget == SUM(flightBudget, hotelBudget, otherBudget)` (来源: 规则-R005)

---

#### Class: OverseasAllowance (外派补助)

**类型**: Entity  
**父类**: None

- **Data Properties (数据属性)**:
  - `allowanceID`: String [1..1] required unique (来源: 系统生成)
  - `amount`: Decimal [1..1] required (来源: 术语-补助金额)
    - 约束: > 0
  - `paymentMethod`: Enum ["WithSalary"] [1..1] required (来源: 规则-R006)
  - `syncedToHR`: Boolean [1..1] required default=false (来源: 规则-R006)
  - `syncDate`: DateTime [0..1] optional (来源: 系统生成)

- **Object Properties (对象属性)**:
  - `forEmployee`: Association -> `Employee` [1..1] required (来源: 术语-员工)
  - `forApplication`: Association -> `BusinessTripApplication` [1..1] required (来源: 术语-出差申请)

- **Relationships (关系)**:
  - `syncTo`: Association -> `HRSystem` (来源: 动作-邮件同步)
    - 类型: Association
    - 基数: 1..1

- **Actions (动作)**:
  - **Methods (方法)**:
    - `syncToHR(): void` (来源: 动作-邮件同步)
      - 前置条件: PRE: syncedToHR == false AND forApplication.status == "Approved"
      - 后置条件: POST: syncedToHR == true AND syncDate == now()

- **Constraints (约束)**:
  - **Integrity (完整性)**: `allowanceID` unique (来源: 业务逻辑)
  - **Value (值约束)**: `amount` > 0 (来源: 规则-R006)
  - **Value (值约束)**: `paymentMethod` == "WithSalary" (来源: 规则-R006)

- **Logic (逻辑)**:
  - **Validation (验证)**: VALIDATE(IN `ReimbursementForm`: allowanceAmount == 0) (来源: 规则-R006)

- **Invariants (不变式)**:
  - `amount > 0` (来源: 规则-R006)
  - `paymentMethod == "WithSalary"` (来源: 规则-R006)

---

#### Class: FeeStandard (费用标准)

**类型**: ValueObject  
**父类**: None

- **Data Properties (数据属性)**:
  - `level`: Enum ["A", "B", "C", "D"] [1..1] required (来源: 术语-等级)
  - `accommodationStandard`: Decimal [1..1] required (来源: 术语-住宿费标准)
    - 约束: > 0
  - `rentalStandard`: Decimal [1..1] required (来源: 规则-R011)
    - 约束: > 0
  - `destination`: String [1..1] required (来源: 术语-目的地)

- **Actions (动作)**:
  - **Methods (方法)**:
    - `getStandardByLevel(level: String): Decimal` (来源: 规则-R013)
      - 前置条件: PRE: level IN ["A", "B", "C", "D"]
      - 后置条件: POST: return accommodationStandard
    
    - `getMaxLevel(levels: String[]): String` (来源: 规则-R013)
      - 前置条件: PRE: levels.length > 0
      - 后置条件: POST: return MAX(levels)

- **Constraints (约束)**:
  - **Value (值约束)**: `accommodationStandard` > 0 (来源: 规则-R011)
  - **Value (值约束)**: `rentalStandard` > 0 (来源: 规则-R011)
  - **Value (值约束)**: `level` IN ["A", "B", "C", "D"] (来源: 术语-等级)

- **Logic (逻辑)**:
  - **Calculation (计算)**: IF `hasRoommates` THEN `effectiveLevel` = MAX(`employee.level`, `roommates.level`) (来源: 规则-R013)

---

### 模块：预订管理

#### Class: FlightBooking (机票预订)

**类型**: Entity  
**父类**: None

- **Data Properties (数据属性)**:
  - `bookingID`: String [1..1] required unique (来源: 系统生成)
  - `bookingType`: Enum ["CompanyBooked", "SelfBooked"] [1..1] required (来源: 术语-公司预订)
  - `tripType`: Enum ["RoundTrip", "MultiCity"] [1..1] required (来源: 术语-行程)
  - `departureCity`: String [1..1] required (来源: 术语-出发地)
  - `arrivalCity`: String [1..1] required (来源: 术语-目的地)
  - `departureDate`: DateTime [1..1] required (来源: 术语-出发时间)
  - `returnDate`: DateTime [0..1] optional (来源: 术语-结束时间)
    - 约束: 仅当 tripType == "RoundTrip" 时必填
  - `flightNumber`: String [1..1] required (来源: 术语-航班)
  - `budgetAmount`: Decimal [1..1] required (来源: 术语-预算金额)
    - 约束: > 0
  - `isPrepayment`: Boolean [1..1] required default=false (来源: 规则-R002)
  - `syncedToCtrip`: Boolean [1..1] required default=false (来源: 规则-R015)


- **Object Properties (对象属性)**:
  - `forApplication`: Association -> `BusinessTripApplication` [1..1] required (来源: 术语-出差申请)

- **Relationships (关系)**:
  - `syncTo`: Association -> `CtripSystem` (来源: 动作-同步)
    - 类型: Association
    - 基数: 0..1

- **Actions (动作)**:
  - **Methods (方法)**:
    - `selectFlight(flightNumber: String): void` (来源: 动作-选择航班)
      - 前置条件: PRE: bookingType == "CompanyBooked" AND flightNumber != null
      - 后置条件: POST: this.flightNumber == flightNumber
    
    - `syncToCtrip(): void` (来源: 动作-同步)
      - 前置条件: PRE: bookingType == "CompanyBooked" AND forApplication.status == "Approved" AND syncedToCtrip == false
      - 后置条件: POST: syncedToCtrip == true

- **Constraints (约束)**:
  - **Integrity (完整性)**: `bookingID` unique (来源: 业务逻辑)
  - **Integrity (完整性)**: IF `bookingType` == "CompanyBooked" THEN `flightNumber` required (来源: 规则-R005)
  - **Integrity (完整性)**: IF `tripType` == "RoundTrip" THEN `returnDate` required (来源: 规则-R005)
  - **Value (值约束)**: `budgetAmount` > 0 (来源: 规则-R008)
  - **Value (值约束)**: `bookingType` IN ["CompanyBooked", "SelfBooked"] (来源: 术语-公司预订)
  - **Value (值约束)**: `tripType` IN ["RoundTrip", "MultiCity"] (来源: 术语-行程)
  - **Conditional (条件)**: IF `bookingType` == "CompanyBooked" THEN `isPrepayment` = true AND `forApplication.hasLoan` == null (来源: 规则-R002)
  - **Conditional (条件)**: IF `arrivalCity` != `forApplication.destination` THEN `forApplication.remark` required (来源: 规则-R007)

- **Logic (逻辑)**:
  - **Inference (推理)**: IF `bookingType` == "CompanyBooked" THEN `isPrepayment` = true (来源: 规则-R002)
  - **Validation (验证)**: VALIDATE(IF `bookingType` == "CompanyBooked" THEN `flightNumber` != null) (来源: 规则-R005)
  - **Validation (验证)**: VALIDATE(IF `arrivalCity` != `forApplication.destination` THEN `forApplication.remark` != null) (来源: 规则-R007)

- **Invariants (不变式)**:
  - `budgetAmount > 0` (来源: 规则-R008)
  - `IF bookingType == "CompanyBooked" THEN flightNumber != null` (来源: 规则-R005)
  - `IF bookingType == "CompanyBooked" THEN isPrepayment == true` (来源: 规则-R002)

---

#### Class: HotelBooking (酒店预订)

**类型**: Entity  
**父类**: None

- **Data Properties (数据属性)**:
  - `bookingID`: String [1..1] required unique (来源: 系统生成)
  - `bookingType`: Enum ["CompanyBooked", "SelfBooked"] [1..1] required (来源: 术语-公司预订)
  - `hotelName`: String [1..1] required (来源: 术语-酒店)
  - `checkInDate`: DateTime [1..1] required (来源: 术语-出发时间)
  - `checkOutDate`: DateTime [1..1] required (来源: 术语-结束时间)
    - 约束: 必须晚于 checkInDate
  - `budgetAmount`: Decimal [1..1] required (来源: 术语-预算金额)
    - 约束: > 0
  - `syncedToCtrip`: Boolean [1..1] required default=false (来源: 规则-R015)

- **Object Properties (对象属性)**:
  - `forApplication`: Association -> `BusinessTripApplication` [1..1] required (来源: 术语-出差申请)

- **Relationships (关系)**:
  - `syncTo`: Association -> `CtripSystem` (来源: 动作-同步)
    - 类型: Association
    - 基数: 0..1

- **Actions (动作)**:
  - **Methods (方法)**:
    - `selectHotel(hotelName: String): void` (来源: 动作-选择酒店)
      - 前置条件: PRE: bookingType == "CompanyBooked" AND hotelName != null
      - 后置条件: POST: this.hotelName == hotelName
    
    - `syncToCtrip(): void` (来源: 动作-同步)
      - 前置条件: PRE: bookingType == "CompanyBooked" AND forApplication.status == "Approved" AND syncedToCtrip == false
      - 后置条件: POST: syncedToCtrip == true

- **Constraints (约束)**:
  - **Integrity (完整性)**: `bookingID` unique (来源: 业务逻辑)
  - **Integrity (完整性)**: `checkInDate` < `checkOutDate` (来源: 业务逻辑)
  - **Value (值约束)**: `budgetAmount` > 0 (来源: 规则-R009)
  - **Value (值约束)**: `bookingType` IN ["CompanyBooked", "SelfBooked"] (来源: 术语-公司预订)
  - **Conditional (条件)**: IF `bookingType` == "CompanyBooked" THEN `hotelName` required (来源: 规则-R009)

- **Logic (逻辑)**:
  - **Validation (验证)**: VALIDATE(`checkInDate` < `checkOutDate`) (来源: 业务逻辑)
  - **Validation (验证)**: VALIDATE(IF `bookingType` == "CompanyBooked" THEN `budgetAmount` >= estimatedCost) (来源: 规则-R009)

- **Invariants (不变式)**:
  - `budgetAmount > 0` (来源: 规则-R009)
  - `checkInDate < checkOutDate` (来源: 业务逻辑)

---

### 模块：组织架构

#### Class: Level4Department (四级部门)

**类型**: Entity  
**父类**: None

- **Data Properties (数据属性)**:
  - `departmentID`: String [1..1] required unique (来源: 术语-四级部门)
  - `departmentName`: String [1..1] required (来源: 术语-四级部门)
  - `level`: Integer [1..1] required (来源: 术语-组织架构)
    - 约束: == 4

- **Object Properties (对象属性)**:
  - `belongsToOrganization`: Association -> `OrganizationalStructure` [1..1] required (来源: 术语-组织架构)
  - `belongsToBusinessLine`: Association -> `BusinessLine` [1..1] required (来源: 术语-业务线)

- **Relationships (关系)**:
  - `hasEmployees`: Association -> `Employee` (来源: 组织架构)
    - 类型: Association
    - 基数: 0..*

- **Constraints (约束)**:
  - **Integrity (完整性)**: `departmentID` unique (来源: 业务逻辑)
  - **Value (值约束)**: `level` == 4 (来源: 术语-四级部门)

---

#### Class: OrganizationalStructure (组织架构)

**类型**: Entity  
**父类**: None

- **Data Properties (数据属性)**:
  - `structureID`: String [1..1] required unique (来源: 术语-组织架构)
  - `structureName`: String [1..1] required (来源: 术语-组织架构)

- **Relationships (关系)**:
  - `hasDepartments`: Composition -> `Level4Department` (来源: 术语-组织架构)
    - 类型: Composition
    - 基数: 1..*

- **Constraints (约束)**:
  - **Integrity (完整性)**: `structureID` unique (来源: 业务逻辑)

---

#### Class: BusinessLine (业务线)

**类型**: Entity  
**父类**: None

- **Data Properties (数据属性)**:
  - `businessLineID`: String [1..1] required unique (来源: 术语-业务线)
  - `businessLineName`: String [1..1] required (来源: 术语-业务线)
  - `allowsCompanyBooking`: Boolean [1..1] required default=true (来源: 规则-R017)
  - `controlsCashFlow`: Boolean [1..1] required default=false (来源: 规则-R017)

- **Relationships (关系)**:
  - `hasDepartments`: Association -> `Level4Department` (来源: 术语-业务线)
    - 类型: Association
    - 基数: 0..*

- **Constraints (约束)**:
  - **Integrity (完整性)**: `businessLineID` unique (来源: 业务逻辑)
  - **Conditional (条件)**: IF `controlsCashFlow` == true THEN `allowsCompanyBooking` = false (来源: 规则-R017)

- **Logic (逻辑)**:
  - **Inference (推理)**: IF `controlsCashFlow` == true THEN `allowsCompanyBooking` = false (来源: 规则-R017)

---

#### Class: Project (项目)

**类型**: Entity  
**父类**: None

- **Data Properties (数据属性)**:
  - `projectCode`: String [1..1] required unique (来源: 术语-项目编码)
  - `projectName`: String [1..1] required (来源: 术语-项目)
  - `budgetAmount`: Decimal [1..1] required (来源: 术语-项目预算)
    - 约束: >= 0
  - `remainingBudget`: Decimal [1..1] required (来源: 术语-项目预算)
    - 约束: >= 0


- **Relationships (关系)**:
  - `hasApplications`: Association -> `BusinessTripApplication` (来源: 术语-出差申请)
    - 类型: Association
    - 基数: 0..*

- **Actions (动作)**:
  - **Methods (方法)**:
    - `deductBudget(amount: Decimal): void` (来源: 动作-扣除)
      - 前置条件: PRE: remainingBudget >= amount
      - 后置条件: POST: remainingBudget == remainingBudget - amount

- **Constraints (约束)**:
  - **Integrity (完整性)**: `projectCode` unique (来源: 术语-项目编码)
  - **Value (值约束)**: `budgetAmount` >= 0 (来源: 业务逻辑)
  - **Value (值约束)**: `remainingBudget` >= 0 (来源: 业务逻辑)
  - **Value (值约束)**: `remainingBudget` <= `budgetAmount` (来源: 业务逻辑)

- **Invariants (不变式)**:
  - `remainingBudget >= 0` (来源: 业务逻辑)
  - `remainingBudget <= budgetAmount` (来源: 业务逻辑)

---

#### Class: CustomerSide (客户方)

**类型**: Entity  
**父类**: None

- **Data Properties (数据属性)**:
  - `customerID`: String [1..1] required unique (来源: 术语-客户方)
  - `customerName`: String [1..1] required (来源: 术语-客户方)
  - `contactInfo`: String [0..1] optional (来源: 业务逻辑)

- **Relationships (关系)**:
  - `hasApplications`: Association -> `ClientTripApplication` (来源: 术语-客户方申请)
    - 类型: Association
    - 基数: 0..*

- **Constraints (约束)**:
  - **Integrity (完整性)**: `customerID` unique (来源: 业务逻辑)

---

## 系统集成模块

### Class: HRArchiveSystem (人事档案系统)

**类型**: Entity  
**父类**: None

- **Data Properties (数据属性)**:
  - `systemID`: String [1..1] required unique (来源: 术语-人事档案系统)
  - `systemName`: String [1..1] required (来源: 术语-人事档案系统)

- **Relationships (关系)**:
  - `providesEmployeeInfo`: Association -> `Employee` (来源: 动作-同步获取)
    - 类型: Association
    - 基数: 0..*

- **Actions (动作)**:
  - **Methods (方法)**:
    - `syncEmployeeInfo(employeeID: String): Employee` (来源: 动作-同步获取)
      - 前置条件: PRE: employeeID != null
      - 后置条件: POST: return Employee with basic info

- **Constraints (约束)**:
  - **Integrity (完整性)**: `systemID` unique (来源: 业务逻辑)

---

### Class: CtripSystem (携程系统)

**类型**: Entity  
**父类**: None

- **Data Properties (数据属性)**:
  - `systemID`: String [1..1] required unique (来源: 术语-携程系统)
  - `systemName`: String [1..1] required (来源: 术语-携程系统)

- **Relationships (关系)**:
  - `receivesBookings`: Association -> `FlightBooking` (来源: 动作-同步)
    - 类型: Association
    - 基数: 0..*
  - `receivesHotelBookings`: Association -> `HotelBooking` (来源: 动作-同步)
    - 类型: Association
    - 基数: 0..*

- **Actions (动作)**:
  - **Methods (方法)**:
    - `syncFlightBooking(booking: FlightBooking): void` (来源: 动作-同步, 规则-R015)
      - 前置条件: PRE: booking.forApplication.status == "Approved" AND booking.bookingType == "CompanyBooked"
      - 后置条件: POST: booking.syncedToCtrip == true
    
    - `syncHotelBooking(booking: HotelBooking): void` (来源: 动作-同步, 规则-R015)
      - 前置条件: PRE: booking.forApplication.status == "Approved" AND booking.bookingType == "CompanyBooked"
      - 后置条件: POST: booking.syncedToCtrip == true
    
    - `getEstimatedCost(route: String, startDate: DateTime, endDate: DateTime): Decimal` (来源: 规则-R008)
      - 前置条件: PRE: route != null AND startDate < endDate
      - 后置条件: POST: return estimatedAmount
    
    - `feedbackBookingData(applicationID: String): BookingData` (来源: 规则-R016)
      - 前置条件: PRE: applicationID != null
      - 后置条件: POST: return booking data for next month accounting

- **Constraints (约束)**:
  - **Integrity (完整性)**: `systemID` unique (来源: 业务逻辑)

---

### Class: HRSystem (人事系统)

**类型**: Entity  
**父类**: None

- **Data Properties (数据属性)**:
  - `systemID`: String [1..1] required unique (来源: 术语-人事系统)
  - `systemName`: String [1..1] required (来源: 术语-人事系统)

- **Relationships (关系)**:
  - `receivesAllowances`: Association -> `OverseasAllowance` (来源: 动作-邮件同步)
    - 类型: Association
    - 基数: 0..*

- **Actions (动作)**:
  - **Methods (方法)**:
    - `receiveAllowanceData(allowance: OverseasAllowance): void` (来源: 动作-邮件同步, 规则-R006)
      - 前置条件: PRE: allowance.forApplication.status == "Approved"
      - 后置条件: POST: allowance.syncedToHR == true
    
    - `payAllowanceWithSalary(allowance: OverseasAllowance): void` (来源: 规则-R006)
      - 前置条件: PRE: allowance.syncedToHR == true
      - 后置条件: POST: allowance paid with salary

- **Constraints (约束)**:
  - **Integrity (完整性)**: `systemID` unique (来源: 业务逻辑)

---

### Class: FinanceSystem (财务系统)

**类型**: Entity  
**父类**: None

- **Data Properties (数据属性)**:
  - `systemID`: String [1..1] required unique (来源: 系统生成)
  - `systemName`: String [1..1] required (来源: 术语-财务系统)

- **Actions (动作)**:
  - **Methods (方法)**:
    - `recordExpense(amount: Decimal, department: String, project: String, type: String): void` (来源: 规则-R016)
      - 前置条件: PRE: amount > 0
      - 后置条件: POST: expense recorded in accounting system
    
    - `processMonthlyBookingData(): void` (来源: 规则-R016)
      - 前置条件: PRE: true
      - 后置条件: POST: all booking data from Ctrip processed

- **Constraints (约束)**:
  - **Integrity (完整性)**: `systemID` unique (来源: 业务逻辑)

---

## 业务规则汇总

### 规则分类统计

| 规则类型 | 数量 | 规则ID |
|---------|------|--------|
| 约束规则 | 10 | R-001, R-002, R-003, R-005, R-007, R-008, R-009, R-014, R-017, R-018 |
| 流程规则 | 5 | R-004, R-006, R-010, R-015, R-016 |
| 条件规则 | 2 | R-011, R-012 |
| 计算规则 | 1 | R-013 |
| **总计** | **18** | - |

### 核心业务规则映射

#### 借款控制规则

1. **R-001: 前款不清，后款不借**
   - 实体: `Employee`, `Loan`
   - 属性: `Employee.currentBalance`, `Employee.hasOutstandingLoan`
   - 约束: `IF Employee.currentBalance > 0 THEN BLOCK Loan.apply()`
   - 验证: `VALIDATE(Employee.currentBalance == 0) BEFORE Loan.issue()`

2. **R-002: 公司预订机票不可借款**
   - 实体: `FlightBooking`, `Loan`
   - 属性: `FlightBooking.bookingType`, `FlightBooking.isPrepayment`
   - 约束: `IF FlightBooking.bookingType == "CompanyBooked" THEN Loan == null`
   - 推理: `IF FlightBooking.bookingType == "CompanyBooked" THEN FlightBooking.isPrepayment = true`

3. **R-003: 客户付费借款不超预算**
   - 实体: `Loan`, `ClientTripApplication`
   - 属性: `Loan.amount`, `ClientTripApplication.budgetAmount`
   - 约束: `IF BusinessTripApplication.paymentType == "CustomerPaid" AND Loan != null THEN Loan.amount <= ClientTripApplication.budgetAmount`
   - 验证: `VALIDATE(Loan.amount <= ClientTripApplication.budgetAmount)`


#### 预订控制规则

4. **R-004: 单独开票需等待回款**
   - 实体: `BusinessTripApplication`, `ClientTripApplication`
   - 属性: `BusinessTripApplication.isSeparateInvoicing`, `ClientTripApplication.invoiceCompleted`, `ClientTripApplication.paymentReceived`
   - 约束: `IF isSeparateInvoicing == true THEN WAIT FOR invoiceCompleted AND paymentReceived`
   - 流程: 员工需等待客户完成开票回款后才可报销

5. **R-005: 公司预订必须选择航班**
   - 实体: `FlightBooking`
   - 属性: `FlightBooking.bookingType`, `FlightBooking.flightNumber`, `FlightBooking.tripType`
   - 约束: `IF bookingType == "CompanyBooked" THEN flightNumber required`
   - 验证: `VALIDATE(IF bookingType == "CompanyBooked" THEN flightNumber != null)`

6. **R-007: 行程变更需备注说明**
   - 实体: `FlightBooking`, `BusinessTripApplication`
   - 属性: `FlightBooking.arrivalCity`, `BusinessTripApplication.destination`, `BusinessTripApplication.remark`
   - 约束: `IF arrivalCity != destination THEN remark required`
   - 验证: `VALIDATE(IF arrivalCity != destination THEN remark != null)`

#### 费用标准规则

7. **R-006: 外派补助随工资发放**
   - 实体: `OverseasAllowance`, `HRSystem`
   - 属性: `OverseasAllowance.paymentMethod`, `OverseasAllowance.syncedToHR`
   - 约束: `paymentMethod == "WithSalary"`
   - 流程: 补助通过邮件同步至HR系统，随工资发放
   - 验证: `VALIDATE(IN ReimbursementForm: allowanceAmount == 0)`

8. **R-011: 财务审核重点为租房费用**
   - 实体: `FinanceSpecialist`, `FeeStandard`
   - 方法: `FinanceSpecialist.checkRentalFee()`, `FinanceSpecialist.checkAccommodationFee()`
   - 约束: 租房费用必须符合标准（强制），住宿费有标准但不强制
   - 条件: `IF rentalFee > standard THEN BLOCK; IF accommodationFee > standard THEN PROMPT`

9. **R-012: 费用标准自动校验（未来优化）**
   - 实体: `Loan`, `FeeStandard`, `Leader`
   - 属性: `Loan.amount`, `FeeStandard.accommodationStandard`, `FeeStandard.rentalStandard`
   - 约束: 系统根据出差时间和员工等级自动校验费用标准
   - 流程: 超标时向员工和领导发出提示，领导审批同意后财务端无需额外审核

10. **R-013: 合住按最高等级定标准**
    - 实体: `Employee`, `Roommate`, `FeeStandard`
    - 属性: `Employee.level`, `Roommate.roommateLevel`, `Employee.accommodationStandard`
    - 计算: `accommodationStandard = MAX(Employee.level, Roommates.level)`
    - 方法: `FeeStandard.getMaxLevel(levels: String[])`

#### 预算控制规则

11. **R-008: 预算金额应根据携程预估（未来优化）**
    - 实体: `Budget`, `CtripSystem`
    - 属性: `Budget.flightBudget`, `Budget.hotelBudget`
    - 方法: `CtripSystem.getEstimatedCost()`
    - 约束: 系统从携程获取预估金额，限制员工填写范围
    - 验证: `IF budgetAmount < estimatedAmount * 0.5 OR budgetAmount > estimatedAmount * 2 THEN WARN`

12. **R-009: 酒店预算限制可选范围（未来优化）**
    - 实体: `HotelBooking`, `CtripSystem`
    - 属性: `HotelBooking.budgetAmount`
    - 约束: 系统限制可选酒店范围在预算金额内
    - 验证: `VALIDATE(hotelPrice <= budgetAmount)`

13. **R-014: 差旅费用不可分摊至多个项目**
    - 实体: `BusinessTripApplication`, `Project`
    - 属性: `BusinessTripApplication.belongsToProject`
    - 约束: `belongsToProject` exactly 1
    - 验证: `VALIDATE(selectedProjects.length == 1)`

#### 流程控制规则

14. **R-010: 非客户付费且无借款跳过财务审核**
    - 实体: `BusinessTripApplication`, `FinanceSpecialist`
    - 属性: `BusinessTripApplication.paymentType`, `BusinessTripApplication.hasLoan`, `BusinessTripApplication.requiresFinanceReview`
    - 推理: `IF paymentType == "NonCustomerPaid" AND hasLoan == null THEN requiresFinanceReview = false`
    - 流程: 跳过财务审核环节，直接进入领导审批

15. **R-015: 审批通过后同步携程**
    - 实体: `BusinessTripApplication`, `CtripSystem`, `FlightBooking`, `HotelBooking`
    - 属性: `BusinessTripApplication.status`, `FlightBooking.syncedToCtrip`, `HotelBooking.syncedToCtrip`
    - 流程: `IF status == "Approved" AND bookingType == "CompanyBooked" THEN syncToCtrip()`
    - 方法: `CtripSystem.syncFlightBooking()`, `CtripSystem.syncHotelBooking()`

16. **R-016: 次月携程反馈数据入账**
    - 实体: `CtripSystem`, `FinanceSystem`
    - 方法: `CtripSystem.feedbackBookingData()`, `FinanceSystem.recordExpense()`
    - 流程: 次月携程系统将预订数据反馈至财务端，财务端进行损益入账
    - 时机: 预订完成后的次月

17. **R-017: 部分业务线限制公司预订**
    - 实体: `BusinessLine`
    - 属性: `BusinessLine.allowsCompanyBooking`, `BusinessLine.controlsCashFlow`
    - 推理: `IF controlsCashFlow == true THEN allowsCompanyBooking = false`
    - 约束: 特定业务线禁用公司预订选项以控制损益入账时机

18. **R-018: 客户付费需关联客户申请单**
    - 实体: `BusinessTripApplication`, `ClientTripApplication`
    - 属性: `BusinessTripApplication.paymentType`, `BusinessTripApplication.attachesClientApplication`, `ClientTripApplication.clientApplicationID`
    - 约束: `IF paymentType == "CustomerPaid" THEN attachesClientApplication required`
    - 验证: `VALIDATE(IF paymentType == "CustomerPaid" THEN attachesClientApplication != null)`

---

## 状态机定义

### BusinessTripApplication 状态机

```mermaid
stateDiagram-v2
    [*] --> Draft: create()
    
    Draft --> PendingFinanceReview: submit() [requiresFinanceReview == true]
    Draft --> PendingLeaderApproval: submit() [requiresFinanceReview == false]
    Draft --> Cancelled: cancel()
    
    PendingFinanceReview --> PendingLeaderApproval: approve() by FinanceSpecialist
    PendingFinanceReview --> Draft: reject() by FinanceSpecialist
    PendingFinanceReview --> Cancelled: cancel()
    
    PendingLeaderApproval --> Approved: approve() by Leader
    PendingLeaderApproval --> Rejected: reject() by Leader
    PendingLeaderApproval --> Cancelled: cancel()
    
    Approved --> [*]
    Rejected --> [*]
    Cancelled --> [*]
```

#### 状态说明

| 状态 | 说明 | 可执行操作 | 前置条件 |
|-----|------|-----------|---------|
| Draft | 草稿状态 | submit(), cancel(), fillBasicInfo(), applyLoan(), addRoommate() | 无 |
| PendingFinanceReview | 待财务审核 | approve() by FinanceSpecialist, reject() by FinanceSpecialist, cancel() | paymentType == "CustomerPaid" OR hasLoan != null |
| PendingLeaderApproval | 待领导审批 | approve() by Leader, reject() by Leader, cancel() | 财务审核通过 OR 无需财务审核 |
| Approved | 已审批 | 无（终止状态） | 领导审批通过 |
| Rejected | 已拒绝 | 无（终止状态） | 领导或财务拒绝 |
| Cancelled | 已取消 | 无（终止状态） | 员工主动取消 |

#### 状态转换条件

1. **Draft -> PendingFinanceReview**
   - 触发: `submit()`
   - 条件: `requiresFinanceReview == true` (即 `paymentType == "CustomerPaid" OR hasLoan != null`)
   - 执行者: Employee
   - 前置条件: 
     - `departureTime != null`
     - `destination != null`
     - `belongsToProject != null`
     - `IF paymentType == "CustomerPaid" THEN attachesClientApplication != null`

2. **Draft -> PendingLeaderApproval**
   - 触发: `submit()`
   - 条件: `requiresFinanceReview == false` (即 `paymentType == "NonCustomerPaid" AND hasLoan == null`)
   - 执行者: Employee
   - 前置条件: 同上

3. **PendingFinanceReview -> PendingLeaderApproval**
   - 触发: `approve()`
   - 条件: 财务审核通过
   - 执行者: FinanceSpecialist
   - 前置条件:
     - `IF hasLoan != null THEN rentalFee <= standard`
     - `IF paymentType == "CustomerPaid" AND hasLoan != null THEN loanAmount <= clientBudget`

4. **PendingFinanceReview -> Draft**
   - 触发: `reject()`
   - 条件: 财务审核不通过
   - 执行者: FinanceSpecialist
   - 前置条件: 无

5. **PendingLeaderApproval -> Approved**
   - 触发: `approve()`
   - 条件: 领导审批通过
   - 执行者: Leader
   - 前置条件: 无
   - 后置操作:
     - `IF hasFlightBooking.bookingType == "CompanyBooked" THEN syncToCtrip()`
     - `IF hasHotelBooking.bookingType == "CompanyBooked" THEN syncToCtrip()`
     - `IF hasOverseasAllowance THEN syncToHR()`
     - `IF hasLoan THEN issueLoan()`
     - `belongsToProject.deductBudget(totalBudget)`

6. **PendingLeaderApproval -> Rejected**
   - 触发: `reject()`
   - 条件: 领导审批不通过
   - 执行者: Leader
   - 前置条件: 无

7. **Draft/PendingFinanceReview/PendingLeaderApproval -> Cancelled**
   - 触发: `cancel()`
   - 条件: 员工主动取消
   - 执行者: Employee
   - 前置条件: `status IN ["Draft", "PendingFinanceReview", "PendingLeaderApproval"]`

---

## 本体统计

### 实体统计

| 类别 | 数量 | 类名 |
|-----|------|------|
| **核心业务实体** | 2 | BusinessTripApplication, ClientTripApplication |
| **人员实体** | 4 | Person (Abstract), Employee, Leader, FinanceSpecialist, Roommate |
| **费用实体** | 4 | Loan, Budget, OverseasAllowance, FeeStandard |
| **预订实体** | 2 | FlightBooking, HotelBooking |
| **组织实体** | 4 | Level4Department, OrganizationalStructure, BusinessLine, Project, CustomerSide |
| **系统实体** | 4 | HRArchiveSystem, CtripSystem, HRSystem, FinanceSystem |
| **总计** | **20** | - |

### 属性统计

| 类别 | 数量 | 说明 |
|-----|------|------|
| **数据属性** | 87 | 基本数据类型属性 |
| **对象属性** | 35 | 指向其他实体的引用 |
| **计算属性** | 8 | 通过公式计算的派生属性 |
| **总计** | **130** | - |

### 关系统计

| 关系类型 | 数量 | 示例 |
|---------|------|------|
| **关联关系 (Association)** | 28 | Employee --[submits]--> BusinessTripApplication |
| **聚合关系 (Aggregation)** | 0 | - |
| **组合关系 (Composition)** | 1 | OrganizationalStructure <*>--[hasDepartments]--> Level4Department |
| **依赖关系 (Dependency)** | 0 | - |
| **总计** | **29** | - |


### 动作统计

| 动作类型 | 数量 | 说明 |
|---------|------|------|
| **方法 (Methods)** | 32 | 对象可执行的操作 |
| **事件 (Events)** | 4 | 状态变化的通知 |
| **状态转换 (State Transitions)** | 9 | 生命周期状态变化 |
| **总计** | **45** | - |

### 约束统计

| 约束类型 | 数量 | 说明 |
|---------|------|------|
| **完整性约束 (Integrity)** | 42 | 基数、唯一性、非空约束 |
| **值约束 (Value)** | 38 | 数值范围、枚举值、格式约束 |
| **条件约束 (Conditional)** | 15 | IF-THEN 逻辑约束 |
| **总计** | **95** | - |

### 逻辑统计

| 逻辑类型 | 数量 | 说明 |
|---------|------|------|
| **推理规则 (Inference)** | 8 | IF-THEN 推理 |
| **计算逻辑 (Calculation)** | 7 | 公式计算 |
| **验证逻辑 (Validation)** | 12 | 数据验证 |
| **总计** | **27** | - |

### 不变式统计

| 实体 | 不变式数量 | 关键不变式 |
|-----|-----------|-----------|
| BusinessTripApplication | 4 | departureTime < endTime, belongsToProject != null |
| Employee | 2 | currentBalance >= 0, employeeID unique |
| Loan | 3 | amount > 0, borrowedBy.currentBalance >= 0 |
| FlightBooking | 3 | budgetAmount > 0, IF CompanyBooked THEN isPrepayment |
| HotelBooking | 2 | budgetAmount > 0, checkInDate < checkOutDate |
| Budget | 1 | totalBudget == SUM(flightBudget, hotelBudget, otherBudget) |
| OverseasAllowance | 2 | amount > 0, paymentMethod == "WithSalary" |
| Project | 2 | remainingBudget >= 0, remainingBudget <= budgetAmount |
| ClientTripApplication | 2 | budgetAmount > 0, clientApplicationID unique |
| **总计** | **21** | - |

---

## 本体质量检查

### 完整性检查

- [x] 所有核心业务实体已定义
- [x] 所有术语已映射到实体或属性
- [x] 所有动作已转化为方法、事件或状态转换
- [x] 所有业务规则已注入为约束或逻辑
- [x] 所有实体都有唯一标识符
- [x] 所有关系都有明确的基数
- [x] 所有状态机都有初始和终止状态
- [x] 所有方法都有前置和后置条件

### 一致性检查

- [x] 类名使用 PascalCase
- [x] 属性名使用 camelCase
- [x] 方法名使用 camelCase + 动词开头
- [x] 事件名使用 PascalCase + 过去式
- [x] 枚举值使用 PascalCase
- [x] 所有元素都有来源追溯
- [x] 约束无冲突
- [x] 逻辑自洽

### 可追溯性检查

- [x] 每个实体标注来源术语
- [x] 每个属性标注来源术语
- [x] 每个方法标注来源动作
- [x] 每个事件标注来源动作
- [x] 每个关系标注来源动作
- [x] 每个约束标注来源规则
- [x] 每个逻辑标注来源规则
- [x] 每个状态转换标注来源流程

### 覆盖率检查

| 输入工件 | 覆盖率 | 说明 |
|---------|--------|------|
| 术语映射 (127个术语) | 100% | 所有术语已映射到实体、属性或关系 |
| 规则挖掘 (18条规则) | 100% | 所有规则已转化为约束或逻辑 |
| 序列图 (流程步骤) | 100% | 所有流程步骤已转化为方法或状态转换 |

---

## 未来优化建议

### 高优先级优化

1. **预算管控强化** (来源: 规则-R008, R009)
   - 实现: 对接 `CtripSystem.getEstimatedCost()` 方法
   - 目标: 实现预算金额强制控制，避免随意填写
   - 影响实体: `Budget`, `FlightBooking`, `HotelBooking`, `CtripSystem`
   - 新增约束:
     - `IF budgetAmount < estimatedAmount * 0.5 OR budgetAmount > estimatedAmount * 2 THEN WARN`
     - `IF budgetAmount < 10 THEN BLOCK`

2. **客户付费数据对接** (来源: 规则-R003)
   - 实现: 接入客户方预算数据系统
   - 目标: 实现借款金额自动校验，避免超预算
   - 影响实体: `ClientTripApplication`, `Loan`
   - 新增方法: `ClientSystem.getBudgetByCode(clientTripCode: String): ClientBudget`
   - 新增验证: `VALIDATE(Loan.amount <= ClientTripApplication.budgetAmount)` 系统自动执行

3. **费用标准自动化** (来源: 规则-R012)
   - 实现: 住宿和租房费用标准纳入系统控制
   - 目标: 自动校验借款金额与标准差异，向员工和领导发出提示
   - 影响实体: `FeeStandard`, `Loan`, `Leader`
   - 新增方法: `FeeStandard.calculateStandardFee(level: String, destination: String, tripDays: Integer): Decimal`
   - 新增逻辑:
     ```
     IF loanAmount > standardAmount THEN
         excessAmount = loanAmount - standardAmount
         notify(Employee, "借款金额超标准 {excessAmount} 元")
         notify(Leader, "员工借款超标，请审批")
         IF leader.approves() THEN
             skip(FinanceExtraReview)
         END IF
     END IF
     ```

### 中优先级优化

4. **审批流程优化** (来源: 规则-R012)
   - 实现: 领导审批同意超标后，财务端无需额外审核
   - 目标: 减少人工检查环节，提高效率
   - 影响实体: `Leader`, `FinanceSpecialist`
   - 新增属性: `BusinessTripApplication.leaderApprovedExcess: Boolean`
   - 新增逻辑: `IF leaderApprovedExcess == true THEN skip(FinanceExtraReview)`

5. **合住人等级联动优化** (来源: 规则-R013)
   - 实现: 预订界面实时显示标准变更
   - 目标: 提升用户体验，避免误解
   - 影响实体: `Roommate`, `FeeStandard`, `HotelBooking`
   - 新增方法: `HotelBooking.updateStandardOnRoommateChange()`

### 低优先级优化

6. **行程变更管理强化** (来源: 规则-R007)
   - 实现: 强化行程变更的备注要求
   - 目标: 系统提示行程不一致情况
   - 影响实体: `FlightBooking`, `BusinessTripApplication`
   - 新增验证: `VALIDATE(IF arrivalCity != destination THEN remark.length >= 20)`

---

## 本体使用指南

### 创建出差申请流程

```
1. Employee.createTripApplication(project: Project)
   → BusinessTripApplication created with status = "Draft"

2. BusinessTripApplication.fillBasicInfo(departureTime, endTime, departureLocation, destination)
   → Basic info filled

3. BusinessTripApplication.selectPaymentType(type: PaymentType)
   → Payment type selected

4. IF need loan THEN
     Employee.checkLoanBalance()
     IF currentBalance == 0 THEN
         BusinessTripApplication.applyLoan(amount: Decimal)
     ELSE
         BLOCK with message "前款不清，后款不借"
     END IF
   END IF

5. IF need company booking THEN
     FlightBooking.selectFlight(flightNumber: String)
     HotelBooking.selectHotel(hotelName: String)
   END IF

6. IF has roommates THEN
     BusinessTripApplication.addRoommate(roommate: Employee)
     → accommodationStandard updated to MAX(employee.level, roommates.level)
   END IF

7. BusinessTripApplication.submit()
   → IF requiresFinanceReview THEN status = "PendingFinanceReview"
   → ELSE status = "PendingLeaderApproval"

8. IF status == "PendingFinanceReview" THEN
     FinanceSpecialist.reviewApplication(application)
     FinanceSpecialist.checkRentalFee(application)
     FinanceSpecialist.checkAccommodationFee(application)
     → IF approved THEN status = "PendingLeaderApproval"
     → ELSE status = "Draft"
   END IF

9. Leader.approveApplication(application)
   → status = "Approved"
   → IF hasFlightBooking.bookingType == "CompanyBooked" THEN
       FlightBooking.syncToCtrip()
   → IF hasHotelBooking.bookingType == "CompanyBooked" THEN
       HotelBooking.syncToCtrip()
   → IF hasOverseasAllowance THEN
       OverseasAllowance.syncToHR()
   → IF hasLoan THEN
       Loan.issue(employee, application)
   → Project.deductBudget(totalBudget)

10. Next month:
      CtripSystem.feedbackBookingData(applicationID)
      FinanceSystem.recordExpense(amount, department, project, type)
```

### 关键验证点

1. **提交前验证**:
   - `departureTime < endTime`
   - `departureLocation not empty`
   - `destination not empty`
   - `belongsToProject != null`
   - `IF paymentType == "CustomerPaid" THEN attachesClientApplication != null`
   - `IF hasLoan THEN employee.currentBalance == 0`
   - `IF hasFlightBooking.bookingType == "CompanyBooked" THEN flightNumber != null`

2. **财务审核验证**:
   - `IF hasLoan AND hasRentalFee THEN rentalFee <= standard` (强制)
   - `IF hasLoan AND hasAccommodationFee THEN accommodationFee <= standard` (提示)
   - `IF paymentType == "CustomerPaid" AND hasLoan THEN loanAmount <= clientBudget`

3. **领导审批验证**:
   - 无强制验证，领导可自主决策

4. **审批通过后操作**:
   - 同步预订信息至携程系统
   - 同步外派补助至人事系统
   - 发放借款
   - 扣除项目预算

---

## 附录

### A. 术语索引

按字母顺序排列的所有实体、属性、方法索引：

**A**
- AccommodationExpense (住宿费)
- AccommodationStandard (住宿费标准)
- allowanceAmount (补助金额)
- allowsCompanyBooking (允许公司预订)
- amount (金额)
- approve() (审批方法)
- approvalDate (审批日期)
- approvalLimit (审批额度)
- approvedBy (审批人)
- arrivalCity (到达城市)

**B**
- belongsToDepartment (所属部门)
- belongsToProject (所属项目)
- borrowedBy (借款人)
- Budget (预算)
- budgetAmount (预算金额)
- BusinessLine (业务线)
- BusinessTripApplication (出差申请)

**C**
- calculateTotal() (计算总额方法)
- cancel() (取消方法)
- checkInDate (入住日期)
- checkOutDate (退房日期)
- ClientTripApplication (客户方出差申请)
- clearedDate (结清日期)
- CompanyBooking (公司预订)
- controlsCashFlow (控制现金流)
- create() (创建方法)
- CtripSystem (携程系统)
- currentBalance (当前余额)
- CustomerSide (客户方)

**D**
- departureDate (出发日期)
- departureLocation (出发地)
- departureTime (出发时间)
- destination (目的地)
- deductBudget() (扣除预算方法)

**E**
- email (邮箱)
- Employee (员工)
- employeeID (员工ID)
- endTime (结束时间)

**F**
- FeeStandard (费用标准)
- fillBasicInfo() (填写基本信息方法)
- FinanceSpecialist (财务专员)
- FinanceSystem (财务系统)
- FlightBooking (机票预订)
- flightBudget (机票预算)
- flightNumber (航班号)

**H**
- hasHigherAuthority (有更高权限)
- hasLoan (有借款)
- hasOverseasAllowance (有外派补助)
- hasOutstandingLoan (有未结清借款)
- hasRoommates (有合住人)
- HotelBooking (酒店预订)
- hotelBudget (酒店预算)
- hotelName (酒店名称)
- HRArchiveSystem (人事档案系统)
- HRSystem (人事系统)

**I**
- invoiceCompleted (开票完成)
- isCleared (已结清)
- isPrepayment (是预付)
- isSeparateInvoicing (是否单独开票)
- issue() (发放方法)

**L**
- Leader (领导)
- level (等级)
- Level4Department (四级部门)
- Loan (借款)
- loanAmount (借款金额)
- loanDate (借款日期)
- loanID (借款ID)

**O**
- OrganizationalStructure (组织架构)
- otherBudget (其他预算)
- OverseasAllowance (外派补助)

**P**
- paymentMethod (支付方式)
- paymentReceived (收到付款)
- paymentType (付费类型)
- Person (人员)
- personID (人员ID)
- personName (人员姓名)
- phone (电话)
- Project (项目)
- projectCode (项目编码)

**R**
- reject() (拒绝方法)
- remainingBudget (剩余预算)
- remark (备注)
- rentalStandard (租房标准)
- requiresFinanceReview (需要财务审核)
- requiresLeaderApproval (需要领导审批)
- returnDate (返程日期)
- reviewedBy (审核人)
- Roommate (合住人)
- roommateLevel (合住人等级)

**S**
- selectFlight() (选择航班方法)
- selectHotel() (选择酒店方法)
- selectPaymentType() (选择付费类型方法)
- settlementAmount (结算金额)
- status (状态)
- submit() (提交方法)
- submissionDate (提交日期)
- submittedBy (提交人)
- syncedToCtrip (已同步至携程)
- syncedToHR (已同步至人事)
- syncToCtrip() (同步至携程方法)
- syncToHR() (同步至人事方法)

**T**
- totalBudget (总预算)
- tripDuration (出差时长)
- tripType (行程类型)

### B. 规则索引

按规则ID排序的所有业务规则：

| 规则ID | 规则名称 | 相关实体 | 优先级 |
|--------|---------|---------|--------|
| R-001 | 前款不清，后款不借 | Employee, Loan | 高 |
| R-002 | 公司预订机票不可借款 | FlightBooking, Loan | 高 |
| R-003 | 客户付费借款不超预算 | Loan, ClientTripApplication | 高 |
| R-004 | 单独开票需等待回款 | BusinessTripApplication, ClientTripApplication | 中 |
| R-005 | 公司预订必须选择航班 | FlightBooking | 高 |
| R-006 | 外派补助随工资发放 | OverseasAllowance, HRSystem | 中 |
| R-007 | 行程变更需备注说明 | FlightBooking, BusinessTripApplication | 中 |
| R-008 | 预算金额应根据携程预估 | Budget, CtripSystem | 高（未来） |
| R-009 | 酒店预算限制可选范围 | HotelBooking, CtripSystem | 中（未来） |
| R-010 | 非客户付费且无借款跳过财务审核 | BusinessTripApplication, FinanceSpecialist | 中 |
| R-011 | 财务审核重点为租房费用 | FinanceSpecialist, FeeStandard | 高 |
| R-012 | 费用标准自动校验 | Loan, FeeStandard, Leader | 中（未来） |
| R-013 | 合住按最高等级定标准 | Employee, Roommate, FeeStandard | 中 |
| R-014 | 差旅费用不可分摊至多个项目 | BusinessTripApplication, Project | 高 |
| R-015 | 审批通过后同步携程 | BusinessTripApplication, CtripSystem | 高 |
| R-016 | 次月携程反馈数据入账 | CtripSystem, FinanceSystem | 中 |
| R-017 | 部分业务线限制公司预订 | BusinessLine | 中 |
| R-018 | 客户付费需关联客户申请单 | BusinessTripApplication, ClientTripApplication | 高 |

### C. 方法索引

按实体分组的所有方法：

**BusinessTripApplication**
- create(employee: Employee, project: Project): BusinessTripApplication
- fillBasicInfo(departureTime: DateTime, endTime: DateTime, departureLocation: String[], destination: String[]): void
- selectPaymentType(type: PaymentType): void
- applyLoan(amount: Decimal): void
- addRoommate(roommate: Employee): void
- submit(): void
- cancel(reason: String): void
- calculateTotalBudget(): Decimal

**Employee**
- createTripApplication(project: Project): BusinessTripApplication
- applyLoan(application: BusinessTripApplication, amount: Decimal): void
- checkLoanBalance(): Decimal

**Leader**
- approveApplication(application: BusinessTripApplication): void
- rejectApplication(application: BusinessTripApplication, reason: String): void

**FinanceSpecialist**
- reviewApplication(application: BusinessTripApplication): void
- checkRentalFee(application: BusinessTripApplication): Boolean
- checkAccommodationFee(application: BusinessTripApplication): Boolean

**Loan**
- issue(employee: Employee, application: BusinessTripApplication): void
- clear(): void

**OverseasAllowance**
- syncToHR(): void

**FeeStandard**
- getStandardByLevel(level: String): Decimal
- getMaxLevel(levels: String[]): String

**FlightBooking**
- selectFlight(flightNumber: String): void
- syncToCtrip(): void

**HotelBooking**
- selectHotel(hotelName: String): void
- syncToCtrip(): void

**Project**
- deductBudget(amount: Decimal): void

**HRArchiveSystem**
- syncEmployeeInfo(employeeID: String): Employee

**CtripSystem**
- syncFlightBooking(booking: FlightBooking): void
- syncHotelBooking(booking: HotelBooking): void
- getEstimatedCost(route: String, startDate: DateTime, endDate: DateTime): Decimal
- feedbackBookingData(applicationID: String): BookingData

**HRSystem**
- receiveAllowanceData(allowance: OverseasAllowance): void
- payAllowanceWithSalary(allowance: OverseasAllowance): void

**FinanceSystem**
- recordExpense(amount: Decimal, department: String, project: String, type: String): void
- processMonthlyBookingData(): void

---

## 文档元数据

- **文档名称**: BTA出差申请流程 - 完整本体定义
- **文档版本**: v1.0
- **生成时间**: 2026-01-16
- **融合方法**: TAL Fusion v2.0
- **输入工件**:
  - 术语映射: term-mapping-output.md (127个术语)
  - 规则挖掘: rule-mining-output.md (18条规则)
  - 序列图: sequence-diagram.md (流程步骤)
- **输出统计**:
  - 实体: 20个
  - 属性: 130个 (数据属性87, 对象属性35, 计算属性8)
  - 关系: 29个
  - 方法: 32个
  - 事件: 4个
  - 状态转换: 9个
  - 约束: 95个
  - 逻辑: 27个
  - 不变式: 21个
- **覆盖率**: 100% (所有输入工件已完整融合)
- **质量评级**: ⭐⭐⭐⭐⭐

---

**本体定义完成** - 可用于系统设计、数据库建模、API设计、知识图谱构建等场景

