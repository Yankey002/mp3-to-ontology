# 财务专访-田芳-260113x_Part1_BTA（阶段二：SVO提取）

> 输入：[财务专访-田芳-260113x_Part1_BTA_对照剧本.md](file:///c:/Users/Qirui/Documents/%E4%B8%AD%E8%BD%AF%E5%B7%A5%E4%BD%9C/129%E9%A1%B9%E7%9B%AE-AI%E8%B4%B9%E6%8E%A7/08-%E5%B7%A5%E5%85%B7%E5%BB%BA%E8%AE%BE/%E8%AF%AD%E9%9F%B3%E8%BD%AC%E5%AE%9E%E4%BD%93%E5%BA%94%E7%94%A8/skills/%E5%9F%BA%E4%BA%8E%20SVO%20%E7%9A%84%E4%B8%A4%E9%98%B6%E6%AE%B5%E6%9C%AC%E4%BD%93%E6%8F%90%E5%8F%96%E6%B3%95skill/stage1-role-normalizer/examples/%E8%B4%A2%E5%8A%A1%E4%B8%93%E8%AE%BF-%E7%94%B0%E8%8A%B3-260113x_Part1_BTA_%E5%AF%B9%E7%85%A7%E5%89%A7%E6%9C%AC.md)
>  
> 格式：仅保留带 `> **🤖 角色视角还原**` 的段落，并补充 `> **📊 SVO 对照**`

---

### 【田芳（财务专员）】

**[03:47]** 这个页面里面所有你现在能看到的已有的字段，它都是从人事档案系统里面带过来的。就是这些员工基本信息都是这些都基本是已经有存在的。再来就是我们的所有的一切出差，他是出差申请流程……国内和国外分点……出差类型……客户付费，还是非客户付费。

> **🤖 角色视角还原**
>
> **[角色: BTASystem]**
> - **动作**: 自动带入员工基本信息字段
> - **对象**: 员工基础信息（姓名/工号/组织等）
> - **来源**: 人事档案系统
>
> **[角色: BTASystem]**
> - **动作**: 提供出差申请表单并区分出差属性
> - **对象**: 出差申请流程（BTA）
> - **字段**: 国内/国外、客户付费/非客户付费

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | BTASystem | Populate | EmployeeProfile | FromHRSystem | FormPrefilled |
> | BTASystem | Categorize | BTAApplication | - | HasDomesticOverseasAndCustomerPaidFlags |

---

### 【田芳（财务专员）】

**[04:17]** ……是否单独开票回款是针对客户付费的……提示员工自己得自行选择……出发时间、结束时间、出发地和目的地……目的地我们是可以多选的……

> **🤖 角色视角还原**
>
> **[角色: Employee]**
> - **动作**: 填写出差申请核心字段
> - **对象**: 出发时间、结束时间、出发地、目的地
>
> **[角色: BTASystem]**
> - **动作**: 对“客户付费”场景提供提示与分支字段
> - **对象**: 是否单独开票回款（客户付费相关）
> - **规则**: IF 客户付费 THEN 提示员工选择“单独开票回款”等字段
>
> **[角色: BTASystem]**
> - **动作**: 支持目的地多选
> - **对象**: 目的地列表（可新增多个地点）

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | Employee | Fill | TripItinerary | - | ItineraryProvided |
> | BTASystem | Prompt | BillingAndCollectionFlag | CustomerPaid | FieldRequired |
> | BTASystem | SupportMultiSelect | Destination | - | MultipleDestinationsAllowed |

---

### 【田芳（财务专员）】

**[04:52]** ……项目编码……员工自己选择……时间也没有限制……先出差后补流程……根据项目之后……出来四级部门……

> **🤖 角色视角还原**
>
> **[角色: Employee]**
> - **动作**: 选择项目编码
> - **对象**: 项目编码字段
> - **现状**: 项目编码不受限（可自主选择）
>
> **[角色: Employee]**
> - **动作**: 填写出差时间与目的说明
> - **对象**: 出差开始/结束时间、出差目的地/目的等
> - **现状**: 时间不强限制（支持先出差后补流程）
>
> **[角色: BTASystem]**
> - **动作**: 根据项目自动带出四级部门
> - **对象**: 四级部门字段
> - **来源**: 组织架构

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | Employee | Select | ProjectCode | - | ProjectSelected |
> | Employee | Fill | TripDatesAndPurpose | - | TripInfoCompleted |
> | BTASystem | Derive | DepartmentLevel4 | ProjectSelected | DepartmentAutoFilled |

---

### 【田芳（财务专员）】

**[05:37]** ……当前余额……报表……员工名下所有的借款余额……前款不清，后款不借……

> **🤖 角色视角还原**
>
> **[角色: LoanChecker]**
> - **动作**: 汇总并展示员工借款余额
> - **对象**: 当前余额字段（员工名下全部借款余额）
> - **来源**: 财务/账面报表（多报表汇总）
>
> **[角色: BTASystem]**
> - **动作**: 拦截新借款/新申请中的借款行为
> - **规则**: IF 存在未清借款 THEN 禁止再借款（前款不清，后款不借）

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | LoanChecker | Aggregate | OutstandingLoanBalance | - | DisplayCurrentBalance |
> | BTASystem | Check | OutstandingLoan | HasOutstandingLoan | BlockNewLoan |

---

### 【田芳（财务专员）】

**[06:02]** ……外派补助……勾选外派补助……随工资发放……报销的时候就不能填补助金额……邮件退给他们……

> **🤖 角色视角还原**
>
> **[角色: Employee]**
> - **动作**: 勾选外派补助并填写补助金额
> - **对象**: 外派补助选项、补助金额字段
> - **适用场景**: 长期出差
>
> **[角色: BTASystem]**
> - **动作**: 提示并限制补助重复报销
> - **规则**: IF 勾选外派补助 THEN 出差报销时禁止再填补助金额
>
> **[角色: NotificationService]**
> - **动作**: 将外派补助相关表单数据发送给人事侧
> - **对象**: 外派补助最终金额、人员与出差信息
> - **方式**: 邮件通知（人事侧用于随工资发放）

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | Employee | Submit | ExpatAllowanceRequest | LongTermTrip | AllowanceRequested |
> | BTASystem | Block | ExpatAllowanceInReimbursement | ExpatAllowanceSelected | DisallowDuplicateAllowance |
> | NotificationService | Notify | HRExpatAllowanceData | ExpatAllowanceSelected | PayrollAllowancePaid |

---

### 【田芳（财务专员）】

**[06:54]** ……公司待定……流程审批之后……同步给协程（携程）……

> **🤖 角色视角还原**
>
> **[角色: Employee]**
> - **动作**: 选择“公司待定”（公司统一预订）
> - **对象**: 公司待定选项
>
> **[角色: BTASystem]**
> - **动作**: 审批通过后同步出差信息到商旅平台
> - **对象**: 出差行程与预订信息
> - **目标**: TravelPlatform（携程）
> - **触发条件**: 流程审批完成/通过

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | Employee | Select | CompanyHoldFlag | - | CompanyHoldSelected |
> | BTASystem | Sync | TripInfo | Approved | SyncedToTravelPlatform |

---

### 【田芳（财务专员）】

**[07:14]** ……公司待定了……要选航班……没选定不了……同步只能选单程……选了公司待定机票和酒店……必须选机票和酒店……填写预算费用……

> **🤖 角色视角还原**
>
> **[角色: Employee]**
> - **动作**: 在公司待定场景下选择航班/行程段
> - **对象**: 航班信息、行程（单程/往返/多程）
>
> **[角色: TravelPlatform]**
> - **动作**: 接收并执行预订
> - **对象**: 航班/酒店预订
> - **限制**: 单次同步只能按单程行程预订（示例：北京→天津；返程需另行处理）
>
> **[角色: BTASystem]**
> - **动作**: 校验公司待定必填项
> - **规则**: IF 勾选公司待定 AND 未选择航班/行程 THEN 无法预订/无法继续
>
> **[角色: BTASystem]**
> - **动作**: 强制选择公司待定费用项并填写预算
> - **规则**: IF 选择公司待定机票/酒店 THEN 必须勾选对应费用项并填写预算金额

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | Employee | Select | FlightItinerary | CompanyHoldSelected | FlightSelected |
> | TravelPlatform | Book | CompanyHoldBooking | TripInfoSynced | BookingCreated |
> | BTASystem | Validate | FlightSelection | CompanyHoldSelectedAndMissingFlight | BlockBooking |
> | BTASystem | Require | BudgetAmount | CompanyHoldTicketOrHotel | BlockSubmitIfMissing |

---

### 【田芳（财务专员）】

**[07:57]** ……目前我们的预算金额没有够控制。

> **🤖 角色视角还原**
>
> **[角色: BudgetChecker]**
> - **动作**: 预算校验（现状）
> - **现状**: 预算金额未做强控制（主要做必填与扣减，不核验合理性）

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | BudgetChecker | Check | BudgetAmount | - | NoHardLimit |

---

### 【田芳（财务专员）】

**[08:04]** ……希望预算金额能控制……携程返回时间段预算金额……员工随意填……系统有控制……勾选机票和酒店必须写预算……

> **🤖 角色视角还原**
>
> **[角色: FinanceSpecialist]**
> - **动作**: 提出预算强控需求
> - **对象**: 机票/酒店预算金额
> - **原因**: 员工可随意填写导致预算不真实、扣减项目预算失真
>
> **[角色: TravelPlatform]**
> - **动作**: 提供行程时间段的预估预算金额（期望能力）
> - **对象**: 机票/酒店预估费用
>
> **[角色: BTASystem]**
> - **动作**: 强制预算金额必填（现状）
> - **规则**: IF 勾选公司待定机票/酒店 THEN 预算金额必填（但金额合理性不强控）

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | FinanceSpecialist | Propose | BudgetHardControl | - | PreventFakeBudget |
> | TravelPlatform | Estimate | TicketAndHotelCost | TripTimeRangeProvided | ProvideEstimate |
> | BTASystem | Require | BudgetAmount | CompanyHoldTicketOrHotel | MandatoryButNoValidation |

---

### 【田芳（财务专员）】

**[09:24]** ……预定酒店需要填写预算……借款就填借款金额……选预定机票之后……公司待定了就不能借……

> **🤖 角色视角还原**
>
> **[角色: BTASystem]**
> - **动作**: 要求酒店预订填写预算
> - **规则**: IF 预订酒店 THEN 必填酒店预算金额
>
> **[角色: Employee]**
> - **动作**: 填写借款金额
> - **对象**: 借款金额字段
>
> **[角色: BTASystem]**
> - **动作**: 限制公司待定机票的借款
> - **规则**: IF 机票为公司待定 THEN 禁止就机票费用发起借款

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | BTASystem | Require | HotelBudget | HotelBooked | Mandatory |
> | Employee | Fill | LoanAmount | NeedsLoan | LoanAmountProvided |
> | BTASystem | Block | TicketLoanRequest | CompanyHoldTicket | DisallowTicketLoan |

---

### 【田芳（财务专员）】

**[10:24]** ……机票和酒店……要求公司待定，不能借的。

> **🤖 角色视角还原**
>
> **[角色: FinancePolicy]**
> - **动作**: 规定机票/酒店必须走公司待定
> - **规则**: IF 机票或酒店为公司统一预订 THEN 禁止借款

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | BTASystem | Enforce | CompanyHoldTicketAndHotel | TicketOrHotelCompanyBooked | DisallowLoan |

---

### 【田芳（财务专员）】

**[10:46]** ……选择公司待定之后……次月携程把待定数据返给我……损益入账……业务线不通过公司待定……领导一直不审批……数据一直可以不用入……

> **🤖 角色视角还原**
>
> **[角色: TravelPlatform]**
> - **动作**: 次月回传公司待定的预订/消费数据
> - **对象**: 公司待定数据（机票/酒店等）
>
> **[角色: FinanceSpecialist]**
> - **动作**: 根据回传数据进行损益入账
> - **对象**: 月度损益/费用入账
>
> **[角色: ProjectPolicy]**
> - **动作**: 业务线限制“公司待定”以控制损益入账节奏
> - **规则**: IF 不走公司待定 THEN 费用可延后至报销审批时才进入入账链路

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | TravelPlatform | Transfer | CompanyHoldConsumptionData | NextMonth | DataReturned |
> | FinanceSpecialist | Transfer | ExpenseToPL | CompanyHoldDataReceived | ExpenseRecognized |
> | ProjectManager | Restrict | CompanyHoldFlag | WantDelayPL | CompanyHoldDisabled |

---

### 【田芳（财务专员）】

**[12:28]** ……出差地和目的地不一样……中途绕了……要领导写……

> **🤖 角色视角还原**
>
> **[角色: Employee]**
> - **动作**: 变更行程（出差地/目的地不一致、途中绕行）
> - **对象**: 行程信息
>
> **[角色: Approver]**
> - **动作**: 要求补充说明或备注并认可变更
> - **规则**: IF 行程绕行/目的地变更 THEN 必须向领导说明并在审批时体现

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | Employee | Update | TripItinerary | DetourOrDestinationChange | ItineraryChanged |
> | Approver | Require | ItineraryChangeReason | DetourOrDestinationChange | MustProvideReason |

---

### 【田芳（财务专员）】

**[12:47]** ……希望机票和酒店能进行预算金额管控……

> **🤖 角色视角还原**
>
> **[角色: FinanceSpecialist]**
> - **动作**: 强调机票/酒店预算管控诉求
> - **对象**: 预算金额管控机制

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | FinanceSpecialist | Propose | BudgetControlMechanism | - | ImproveBudgetAccuracy |

---

### 【田芳（财务专员）】

**[13:22]** ……根据项目就直接扣项目预算……预算只有十块钱结果花一万……钻空子少扣预算……希望根据携程预估金额……

> **🤖 角色视角还原**
>
> **[角色: BTASystem]**
> - **动作**: 按项目扣减预算
> - **对象**: 项目预算
> - **现状**: 主要依据填写的预算总项扣减
>
> **[角色: FinanceSpecialist]**
> - **动作**: 指出预算填写与实际花费差异问题
> - **对象**: 预算真实性、项目预算扣减准确性
>
> **[角色: TravelPlatform]**
> - **动作**: 提供机票/酒店预估金额（期望用于预算参考/强控）
> - **对象**: 行程时间段内的预估费用

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | BTASystem | Transfer | ProjectBudgetDeduction | BudgetSubmitted | BudgetDeducted |
> | FinanceSpecialist | Verify | BudgetVariance | LargeBudgetVariance | NeedHardControl |
> | TravelPlatform | Estimate | TicketAndHotelCost | TripTimeRangeProvided | ProvideEstimate |

---

### 【田芳（财务专员）】

**[14:07]** ……客户付费……借款金额不应该超过客户方预算金额……不然公司亏本……

> **🤖 角色视角还原**
>
> **[角色: Employee]**
> - **动作**: 在客户付费场景提交出差申请并申请借款
> - **对象**: 借款金额、客户方预算相关材料（附件）
>
> **[角色: FinanceSpecialist]**
> - **动作**: 核对借款金额是否超过客户方预算
> - **对象**: 借款金额 vs 客户方预算金额
> - **规则**: IF 借款金额 > 客户方预算金额 THEN 风险提示/应拦截（现状为人工检查）

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | Employee | Submit | LoanRequest | CustomerPaid | LoanRequested |
> | FinanceSpecialist | Verify | LoanAmountVsCustomerBudget | CustomerPaid | AlertIfExceeds |

---

### 【田芳（财务专员）】

**[14:43]** ……财务会检查……没有强控。

> **🤖 角色视角还原**
>
> **[角色: FinanceSpecialist]**
> - **动作**: 人工检查客户方预算与借款金额一致性
> - **现状**: 系统未做强控拦截

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | FinanceSpecialist | Verify | LoanAmountVsCustomerBudget | CustomerPaid | ManualCheck |

---

### 【田芳（财务专员）】

**[14:56]** ……系统没办法去关联……有些业务线有系统数据……预算金额明细表……

> **🤖 角色视角还原**
>
> **[角色: BTASystem]**
> - **动作**: 关联客户方预算数据（改进方向）
> - **对象**: 客户方预算明细表/系统数据
> - **现状**: 当前系统关联能力不足

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | BTASystem | Transfer | CustomerBudgetData | DataAvailableFromBusinessSystem | BudgetLinked |

---

### 【田芳（财务专员）】

**[16:29]** ……出差报销接了客户方数据……出差申请也应该接客户方预算金额……借款金额和预算金不应该超过……

> **🤖 角色视角还原**
>
> **[角色: FinanceSpecialist]**
> - **动作**: 提出在“出差申请”阶段接入客户方预算数据
> - **对象**: 客户方预算金额、借款金额、申请预算金额
> - **规则**: IF 客户付费 THEN 借款金额与申请预算金额不应超过客户方预算

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | FinanceSpecialist | Propose | CustomerBudgetIntegration | CustomerPaid | EnableHardCheck |

---

### 【田芳（财务专员）】

**[17:54]** ……系统不支持分摊……只能填一个项目……

> **🤖 角色视角还原**
>
> **[角色: BTASystem]**
> - **动作**: 限制项目分摊
> - **规则**: IF 提交出差申请 THEN 只能选择一个项目，不支持多项目分摊

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | BTASystem | Restrict | ProjectAllocation | SubmitBTAApplication | SingleProjectOnly |

---

### 【田芳（财务专员）】

**[18:22]** ……非客户付费……不借款不经过财务审核……

> **🤖 角色视角还原**
>
> **[角色: BTASystem]**
> - **动作**: 根据是否借款决定是否进入财务审核
> - **规则**: IF 不借款 THEN 不进入财务审核节点
>
> **[角色: FinanceSpecialist]**
> - **动作**: 在进入财务审核时执行审核
> - **对象**: 出差申请（尤其是含借款的申请）

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | BTASystem | Transfer | FinanceReviewRouting | HasLoan | EnterFinanceReview |
> | BTASystem | Transfer | FinanceReviewRouting | NoLoan | BypassFinanceReview |
> | FinanceSpecialist | Verify | BTAApplication | EnterFinanceReview | ReviewPerformed |

---

### 【田芳（财务专员）】

**[18:51]** ……租房费用……看超不超标……把标准纳入……提示差异……领导批了就没问题……

> **🤖 角色视角还原**
>
> **[角色: FinanceSpecialist]**
> - **动作**: 审核租房费用是否超标
> - **对象**: 租房费用 vs 租房标准
>
> **[角色: FinancePolicy]**
> - **动作**: 定义住宿/租房标准
> - **对象**: 住宿费标准、租房标准
>
> **[角色: FinanceSpecialist]**
> - **动作**: 提出标准自动比对与差异提示需求
> - **对象**: 借款金额 vs 标准金额差异提示
> - **期望规则**: IF 借款金额与标准差异过大 THEN 系统提示领导与申请人
>
> **[角色: Approver]**
> - **动作**: 审批并认可超标准差异
> - **对象**: 借款金额/标准差异

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | FinanceSpecialist | Verify | RentalFeeVsStandard | HasRentalFee | FlagIfOverStandard |
> | BTASystem | Provide | LodgingAndRentalStandard | - | StandardAvailable |
> | FinanceSpecialist | Propose | StandardAutoComparison | LargeDiff | NotifyApprover |
> | Approver | Approve | HighLoanAmount | AcceptDiff | Approved |

---

### 【田芳（财务专员）】

**[20:19]** ……多人合住……写合住人是谁……等级不同……住宿费标准参照高等级……

> **🤖 角色视角还原**
>
> **[角色: Employee]**
> - **动作**: 填写合住人信息
> - **对象**: 合住人字段
>
> **[角色: BTASystem]**
> - **动作**: 按合住人等级确定住宿标准（取高等级）
> - **规则**: IF 合住多人且等级不同 THEN 住宿标准按更高等级计算

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | Employee | Fill | CoStayPartner | CoStay | PartnerRecorded |
> | BTASystem | Calculate | LodgingStandard | DifferentGrades | UseHigherGradeStandard |

---

### 【田芳（财务专员）】

**[20:52]** ……公司待定……把合住人的等级协同给携程……酒店标准变了……

> **🤖 角色视角还原**
>
> **[角色: BTASystem]**
> - **动作**: 在公司待定场景同步合住人等级到商旅平台
> - **对象**: 合住人等级、酒店预订标准
> - **目标**: TravelPlatform（携程）
>
> **[角色: TravelPlatform]**
> - **动作**: 按同步后的等级标准展示/约束可订酒店
> - **对象**: 可订酒店范围（标准随等级变化）

> **📊 SVO 对照**
> | Subject | Verb | Object | Condition | Effect |
> |---------|------|--------|-----------|--------|
> | BTASystem | Sync | CoStayPartnerGrade | CompanyHoldHotel | SyncedToTravelPlatform |
> | TravelPlatform | Display | AvailableHotels | LodgingStandardUpdated | ShowByStandard |

---

## 📊 SVO 汇总表

| # | Subject | Verb | Object | Condition | Effect |
|---|---------|------|--------|-----------|--------|
| 1 | BTASystem | Populate | EmployeeProfile | FromHRSystem | FormPrefilled |
| 2 | BTASystem | Categorize | BTAApplication | - | HasDomesticOverseasAndCustomerPaidFlags |
| 3 | Employee | Fill | TripItinerary | - | ItineraryProvided |
| 4 | BTASystem | Prompt | BillingAndCollectionFlag | CustomerPaid | FieldRequired |
| 5 | BTASystem | SupportMultiSelect | Destination | - | MultipleDestinationsAllowed |
| 6 | Employee | Select | ProjectCode | - | ProjectSelected |
| 7 | Employee | Fill | TripDatesAndPurpose | - | TripInfoCompleted |
| 8 | BTASystem | Derive | DepartmentLevel4 | ProjectSelected | DepartmentAutoFilled |
| 9 | LoanChecker | Aggregate | OutstandingLoanBalance | - | DisplayCurrentBalance |
| 10 | BTASystem | Check | OutstandingLoan | HasOutstandingLoan | BlockNewLoan |
| 11 | Employee | Submit | ExpatAllowanceRequest | LongTermTrip | AllowanceRequested |
| 12 | BTASystem | Block | ExpatAllowanceInReimbursement | ExpatAllowanceSelected | DisallowDuplicateAllowance |
| 13 | NotificationService | Notify | HRExpatAllowanceData | ExpatAllowanceSelected | PayrollAllowancePaid |
| 14 | Employee | Select | CompanyHoldFlag | - | CompanyHoldSelected |
| 15 | BTASystem | Sync | TripInfo | Approved | SyncedToTravelPlatform |
| 16 | Employee | Select | FlightItinerary | CompanyHoldSelected | FlightSelected |
| 17 | TravelPlatform | Book | CompanyHoldBooking | TripInfoSynced | BookingCreated |
| 18 | BTASystem | Validate | FlightSelection | CompanyHoldSelectedAndMissingFlight | BlockBooking |
| 19 | BTASystem | Require | BudgetAmount | CompanyHoldTicketOrHotel | BlockSubmitIfMissing |
| 20 | BudgetChecker | Check | BudgetAmount | - | NoHardLimit |
| 21 | FinanceSpecialist | Propose | BudgetHardControl | - | PreventFakeBudget |
| 22 | TravelPlatform | Estimate | TicketAndHotelCost | TripTimeRangeProvided | ProvideEstimate |
| 23 | BTASystem | Require | BudgetAmount | CompanyHoldTicketOrHotel | MandatoryButNoValidation |
| 24 | BTASystem | Require | HotelBudget | HotelBooked | Mandatory |
| 25 | Employee | Fill | LoanAmount | NeedsLoan | LoanAmountProvided |
| 26 | BTASystem | Block | TicketLoanRequest | CompanyHoldTicket | DisallowTicketLoan |
| 27 | BTASystem | Enforce | CompanyHoldTicketAndHotel | TicketOrHotelCompanyBooked | DisallowLoan |
| 28 | TravelPlatform | Transfer | CompanyHoldConsumptionData | NextMonth | DataReturned |
| 29 | FinanceSpecialist | Transfer | ExpenseToPL | CompanyHoldDataReceived | ExpenseRecognized |
| 30 | ProjectManager | Restrict | CompanyHoldFlag | WantDelayPL | CompanyHoldDisabled |
| 31 | Employee | Update | TripItinerary | DetourOrDestinationChange | ItineraryChanged |
| 32 | Approver | Require | ItineraryChangeReason | DetourOrDestinationChange | MustProvideReason |
| 33 | FinanceSpecialist | Propose | BudgetControlMechanism | - | ImproveBudgetAccuracy |
| 34 | BTASystem | Transfer | ProjectBudgetDeduction | BudgetSubmitted | BudgetDeducted |
| 35 | FinanceSpecialist | Verify | BudgetVariance | LargeBudgetVariance | NeedHardControl |
| 36 | TravelPlatform | Estimate | TicketAndHotelCost | TripTimeRangeProvided | ProvideEstimate |
| 37 | Employee | Submit | LoanRequest | CustomerPaid | LoanRequested |
| 38 | FinanceSpecialist | Verify | LoanAmountVsCustomerBudget | CustomerPaid | AlertIfExceeds |
| 39 | FinanceSpecialist | Verify | LoanAmountVsCustomerBudget | CustomerPaid | ManualCheck |
| 40 | BTASystem | Transfer | CustomerBudgetData | DataAvailableFromBusinessSystem | BudgetLinked |
| 41 | FinanceSpecialist | Propose | CustomerBudgetIntegration | CustomerPaid | EnableHardCheck |
| 42 | BTASystem | Restrict | ProjectAllocation | SubmitBTAApplication | SingleProjectOnly |
| 43 | BTASystem | Transfer | FinanceReviewRouting | HasLoan | EnterFinanceReview |
| 44 | BTASystem | Transfer | FinanceReviewRouting | NoLoan | BypassFinanceReview |
| 45 | FinanceSpecialist | Verify | BTAApplication | EnterFinanceReview | ReviewPerformed |
| 46 | FinanceSpecialist | Verify | RentalFeeVsStandard | HasRentalFee | FlagIfOverStandard |
| 47 | BTASystem | Provide | LodgingAndRentalStandard | - | StandardAvailable |
| 48 | FinanceSpecialist | Propose | StandardAutoComparison | LargeDiff | NotifyApprover |
| 49 | Approver | Approve | HighLoanAmount | AcceptDiff | Approved |
| 50 | Employee | Fill | CoStayPartner | CoStay | PartnerRecorded |
| 51 | BTASystem | Calculate | LodgingStandard | DifferentGrades | UseHigherGradeStandard |
| 52 | BTASystem | Sync | CoStayPartnerGrade | CompanyHoldHotel | SyncedToTravelPlatform |
| 53 | TravelPlatform | Display | AvailableHotels | LodgingStandardUpdated | ShowByStandard |

---

## ⚖️ 物理定律校验

✅ 所有 Subject 均为 Agent（人/系统/外部系统）  
✅ 未出现资源类对象作为 Subject

