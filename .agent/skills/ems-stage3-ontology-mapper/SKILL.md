---
name: svo-ontology-mapper
description: |
  将 SVO 三元组映射为符合企业系统要求的本体 JSON 格式。
  这是 SVO 本体提取法的第三阶段：本体映射 (Ontology Mapping)。
  当用户需要：(1) 从 SVO 生成最终 JSON (2) 构建符合系统导入格式的本体 (3) 整合对象/规则/动作 时使用。
---

# 本体映射 (Ontology Mapping)

> **SVO 本体提取法 - 第三阶段**  
> 将 SVO 三元组映射为可导入系统的本体 JSON 结构。

## 🚀 快速开始

### 使用方式

```
用户: 根据 @[CAA_SVO_output.md] 生成最终本体 JSON
你: [映射 SVO，输出符合系统格式的 JSON]
```

### 工作流程

1. **读取** SVO 汇总表
2. **识别** Subject → 角色/系统对象
3. **识别** Object → 业务对象 (单据/凭证/主数据)
4. **提取** 属性 (从上下文推断)
5. **映射** Verb → action_types
6. **映射** Condition/Effect → logic_rules
7. **生成** 符合格式的 JSON
8. **验证** 必填字段完整性
9. **(可选)** 生成 Excel 交付物

### 功能扩展：生成 Excel

生成 JSON 后，可以使用内置脚本将其转换为 Excel 文件：

```bash
python scripts/json_to_excel.py -i output.json -o ontology.xlsx
```

---

## 📐 输出格式 (系统兼容)

### 必须遵循的根结构

```json
{
  "objects": [...],
  "logic_rules": [...],
  "action_types": [...]
}
```

### Object 必填字段

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `object_type` | string | ✅ | 对象标识 (英文, PascalCase) |
| `display_name` | string | ✅ | 中文显示名 |
| `primary_key` | string | ✅ | 主键字段名 |
| `properties` | array | ✅ | 属性列表 |
| `description` | string | ❌ | 对象描述 |
| `relationship_notes` | string | ❌ | 关系说明 (自然语言) |
| `category` | string | ❌ | 对象类别 (增强字段) |
| `lifecycle` | array | ❌ | 生命周期状态 (增强字段) |

### Property 必填字段

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `name` | string | ✅ | 属性名 |
| `type` | string | ✅ | 数据类型 |
| `description` | string | ❌ | 属性描述 |
| `is_foreign_key` | boolean | ❌ | 是否外键 |
| `references` | string | ❌ | 外键引用目标 |

### 数据类型

| 类型 | 示例值 |
|------|--------|
| `String` | 文本字段 |
| `Double` | 金额、数值 |
| `Integer` | 整数 |
| `Boolean` | 是/否 |
| `DateTime` | 日期时间 |
| `List<String>` | 字符串列表 |

---

## 🔄 SVO → 本体映射规则

### 规则 1: Subject 映射

| SVO Subject 类型 | 映射目标 | 处理方式 |
|------------------|----------|----------|
| HumanRole (Employee, Approver...) | `Employee` 对象 | 合并为单一 Employee 对象，使用 `role_tags` 区分 |
| SystemRole (InvoiceOCR, LoanChecker...) | 独立对象 | 作为 `category: "System"` 的独立对象 |
| Document 类 | `objects` 数组 | 作为核心业务对象 |

**角色合并示例**:

```
SVO 中出现: Employee, FinanceSpecialist, Approver, Cashier
↓
合并为:
{
  "object_type": "Employee",
  "properties": [
    {"name": "role_tags", "type": "List<String>", 
     "description": "['General_User', 'Approver', 'Finance_Specialist', 'Cashier']"}
  ]
}
```

### 规则 2: Object 映射

| SVO Object 类型 | 映射目标 | category |
|-----------------|----------|----------|
| Application, Form | Document | 单据类对象 |
| Invoice, Contract | Evidence | 凭证类对象 |
| Project, Department | MasterData | 主数据对象 |
| Amount, Budget | 属性 | 嵌入到对应对象的 properties |

### 规则 3: Verb → action_types

```
SVO: Subject=Employee, Verb=Submit, Object=BTA_Application
↓
{
  "action_type": "submit_bta",
  "display_name": "提交BTA",
  "performed_by": "Employee",
  "inputs": ["BTA_Application"]
}
```

### 规则 4: Condition/Effect → logic_rules

```
SVO: Condition="存在未还借款", Effect="禁止发起新借款"
↓
{
  "rule_id": "rule_outstanding_loan_check",
  "display_name": "未还借款校验",
  "logic_expression": "IF (outstanding_loan > 0) THEN BLOCK",
  "severity": "high",
  "type": "validation"
}
```

---

## 📋 映射步骤详解

### Step 1: 收集所有 Subject

从 SVO 汇总表中提取所有唯一的 Subject：

```markdown
| Subject 列表 | 类型 |
|--------------|------|
| Employee | HumanRole |
| FinanceSpecialist | HumanRole |
| LoanChecker | SystemRole |
| InvoiceOCR | SystemRole |
```

**决策**: 同类 HumanRole 合并为 Employee，SystemRole 保留为独立对象。

### Step 2: 收集所有 Object

```markdown
| Object 列表 | 类型 | 映射 |
|-------------|------|------|
| LoanApplication | Document | → objects[] |
| Invoice | Evidence | → objects[] |
| Amount | Attribute | → 嵌入 properties |
```

### Step 3: 推断属性

从 SVO 的上下文和原始剧本中推断对象属性：

```
原文提到: "申请单唯一编号"、"项目编码"、"借款金额"
↓
properties: [
  {"name": "bta_id", "type": "String", "description": "申请单唯一编号"},
  {"name": "project_code", "type": "String", "is_foreign_key": true},
  {"name": "borrowing_amount", "type": "Double"}
]
```

### Step 4: 构建 relationship_notes

从 SVO 的关系中生成自然语言描述：

```
SVO: Employee → Submit → BTA_Application
SVO: BTA_Application → BelongsTo → Project
↓
"relationship_notes": "【BTA申请单】由【员工】发起；关联至【项目】。"
```

### Step 5: 生成 JSON

组装最终 JSON 结构。

---

## 📐 输出模板

```json
{
  "objects": [
    {
      "object_type": "ObjectName",
      "display_name": "中文名",
      "description": "一句话描述",
      "category": "Document | Evidence | MasterData | Role | Policy | System",
      "relationship_notes": "【A】与【B】的关系描述",
      "primary_key": "id_field",
      "lifecycle": ["Status1", "Status2"],
      "properties": [
        {"name": "field_name", "type": "String", "description": "说明", "required": true},
        {"name": "fk_field", "type": "String", "is_foreign_key": true, "references": "OtherObject.id"}
      ]
    }
  ],
  "logic_rules": [
    {
      "rule_id": "rule_xxx",
      "display_name": "规则名称",
      "description": "规则描述",
      "severity": "high | medium | low",
      "type": "validation | constraint | automation",
      "logic_expression": "IF ... THEN ...",
      "on_violation": "BLOCK | WARN | AUTO_EXECUTE"
    }
  ],
  "action_types": [
    {
      "action_type": "action_name",
      "display_name": "动作名称",
      "performed_by": "Employee (role_tags: xxx)",
      "description": "动作描述",
      "precondition": "前置条件",
      "postcondition": "后置影响",
      "inputs": ["Input1", "Input2"]
    }
  ]
}
```

---

## ⚠️ 常见陷阱

### 陷阱 1: 遗漏必填字段

```
❌ 错误: 缺少 object_type 或 primary_key
✅ 正确: 确保每个对象都有 object_type, display_name, primary_key, properties
```

### 陷阱 2: 角色对象冗余

```
❌ 错误: 为 FinanceSpecialist, Approver, Cashier 分别创建对象
✅ 正确: 合并为 Employee 对象，使用 role_tags 区分
```

### 陷阱 3: 属性类型不规范

```
❌ 错误: "type": "金额" 或 "type": "string" (小写)
✅ 正确: "type": "Double" 或 "type": "String" (首字母大写)
```

---

## 📚 参考资源

| 文档 | 内容 | 何时加载 |
|------|------|----------|
| [json-schema.md](./references/json-schema.md) | 完整 JSON Schema 定义 | 需要精确字段规范时 |
| [mapping-rules.md](./references/mapping-rules.md) | 详细映射规则 | 遇到复杂映射场景时 |

---

## ✅ 质量检查

完成映射后自检:

- [ ] 每个 object 都有 `object_type`、`primary_key`、`properties`
- [ ] 属性 `type` 使用标准类型 (String/Double/Boolean/DateTime/List<T>)
- [ ] 同类角色已合并为 Employee + role_tags
- [ ] logic_rules 包含 `rule_id`、`logic_expression`
- [ ] action_types 包含 `action_type`、`performed_by`
- [ ] JSON 语法正确，可被解析

---

## 🔗 上下阶段

**上一阶段**: `svo-extractor` - SVO 原子提取  
**输出**: 可导入系统的本体 JSON 文件
