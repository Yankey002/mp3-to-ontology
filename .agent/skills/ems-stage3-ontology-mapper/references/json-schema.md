# 本体 JSON Schema 定义 v4.0

> 兼容老板系统的导入格式，同时支持增强字段

---

## 根结构

```json
{
  "objects": [BusinessObject, ...],
  "logic_rules": [LogicRule, ...],
  "action_types": [ActionType, ...]
}
```

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `objects` | array | ✅ | 业务对象列表 |
| `logic_rules` | array | ❌ | 业务规则列表 |
| `action_types` | array | ❌ | 动作类型列表 |

---

## BusinessObject

```json
{
  "object_type": "BTA_Application",
  "display_name": "BTA申请单",
  "description": "差旅申请表单",
  "category": "Document",
  "relationship_notes": "【BTA申请单】由【员工】发起",
  "primary_key": "bta_id",
  "lifecycle": ["Draft", "Approved", "Archived"],
  "properties": [...]
}
```

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `object_type` | string | ✅ | 对象标识 (PascalCase) |
| `display_name` | string | ✅ | 中文显示名 |
| `primary_key` | string | ✅ | 主键字段名 |
| `properties` | array | ✅ | 属性列表 |
| `description` | string | ❌ | 对象描述 |
| `category` | string | ❌ | Document/Evidence/MasterData/Role/Policy/System |
| `relationship_notes` | string | ❌ | 关系描述 (自然语言) |
| `lifecycle` | array | ❌ | 生命周期状态列表 |

---

## Property

```json
{
  "name": "project_code",
  "type": "String",
  "description": "关联项目编码",
  "is_foreign_key": true,
  "references": "Project.project_code",
  "required": true
}
```

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `name` | string | ✅ | 属性名 |
| `type` | string | ✅ | 数据类型 |
| `description` | string | ❌ | 属性描述 |
| `is_foreign_key` | boolean | ❌ | 是否外键 |
| `references` | string | ❌ | 外键引用 (格式: Object.field) |
| `required` | boolean | ❌ | 是否必填 |
| `validation` | string/object | ❌ | 校验规则 |

### 数据类型枚举

| 类型 | 说明 |
|------|------|
| `String` | 文本 |
| `Double` | 浮点数/金额 |
| `Integer` | 整数 |
| `Boolean` | 布尔值 |
| `DateTime` | 日期时间 |
| `List<String>` | 字符串列表 |
| `List<T>` | 泛型列表 |

---

## LogicRule

```json
{
  "rule_id": "rule_hwg_zero_borrowing",
  "display_name": "HWG/ABG借款红线校验",
  "description": "HWG/ABG项目借款金额必须为0",
  "severity": "high",
  "type": "validation",
  "logic_expression": "IF (Project.project_type IN ['HWG', 'ABG']) AND (borrowing_amount > 0) THEN VIOLATION",
  "on_violation": "BLOCK"
}
```

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `rule_id` | string | ✅ | 规则标识 |
| `display_name` | string | ✅ | 规则名称 |
| `description` | string | ❌ | 规则描述 |
| `logic_expression` | string | ✅ | 逻辑表达式 |
| `severity` | string | ❌ | high/medium/low |
| `type` | string | ❌ | validation/constraint/automation |
| `on_violation` | string | ❌ | BLOCK/WARN/AUTO_EXECUTE |

---

## ActionType

```json
{
  "action_type": "submit_bta",
  "display_name": "提交BTA",
  "performed_by": "Employee",
  "description": "申请人填写表单并提交",
  "precondition": "所有必填字段已填写",
  "postcondition": "状态变更为'Pending_Approval'",
  "inputs": ["BTA_Application", "List<BTA_Expense_Line>"]
}
```

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `action_type` | string | ✅ | 动作标识 |
| `display_name` | string | ✅ | 动作名称 |
| `performed_by` | string | ✅ | 执行者 |
| `description` | string | ❌ | 动作描述 |
| `inputs` | array | ❌ | 输入参数 |
| `precondition` | string | ❌ | 前置条件 |
| `postcondition` | string | ❌ | 后置影响 |
| `triggers_rule` | array | ❌ | 触发的规则列表 |
