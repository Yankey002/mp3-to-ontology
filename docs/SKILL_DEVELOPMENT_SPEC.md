# Skills 开发规范

> **目标**: 创建真正有效、大模型可完全遵守的 Skills
> 
> **基于**: Anthropic 官方 skill-creator + Agent Skills Spec

---

## 一、核心原则

### 1.1 简洁至上

Context window 是共享资源——与系统提示、对话历史、其他 Skills 竞争空间。

**黄金法则**:
- Claude 已经非常聪明，只添加它**不知道**的信息
- 每段内容都要问：「这值得消耗 token 吗？」
- **优先使用简洁示例，而非冗长解释**

```markdown
# ❌ 错误: 冗长解释
当你需要处理 PDF 文件时，你应该使用 pdfplumber 库，
这是一个强大的 Python 库，可以提取文本、表格等内容...

# ✅ 正确: 简洁示例
## PDF 文本提取
​```python
import pdfplumber
with pdfplumber.open("file.pdf") as pdf:
    text = pdf.pages[0].extract_text()
​```
```

### 1.2 自由度适配

根据任务**脆弱性**调整指令精确度：

| 自由度 | 适用场景 | 格式 |
|--------|----------|------|
| **高** | 多种方案均可、依赖上下文判断 | 文本描述/指南 |
| **中** | 有推荐模式、允许少量变化 | 伪代码/带参数脚本 |
| **低** | 操作脆弱易错、必须一致性 | 具体脚本/无参数 |

> **比喻**: 悬崖边的窄桥需要精确护栏 (低自由度)，开阔草原可自由探索 (高自由度)

### 1.3 渐进式披露

三层加载机制，按需消耗 context：

```
1. Metadata (name + description)  →  始终加载 (~100 词)
2. SKILL.md Body                  →  触发时加载 (<5k 词)
3. Bundled Resources              →  按需加载 (无限制)
```

---

## 二、目录结构规范

```
skill-name/
├── SKILL.md              # [必需] 主入口文件
├── scripts/              # [可选] 可执行脚本 (Python/Bash/JS)
├── references/           # [可选] 参考文档 (按需加载)
├── assets/               # [可选] 输出资源 (模板/图片/字体)
└── examples/             # [可选] 使用示例
```

### 2.1 命名规范

| 元素 | 规范 | 示例 |
|------|------|------|
| Skill 名称 | 小写 + 连字符 | `drawio-swimlane` |
| 脚本文件 | snake_case | `rotate_pdf.py` |
| 参考文档 | kebab-case 或描述性 | `design-guidelines.md` |

### 2.2 禁止创建的文件

**Skills 只应包含 AI 执行任务所需的文件**，禁止添加：

- ❌ `README.md`、`INSTALLATION_GUIDE.md`
- ❌ `CHANGELOG.md`、`QUICK_REFERENCE.md`
- ❌ 任何面向人类用户的辅助文档

---

## 三、SKILL.md 编写规范

### 3.1 Frontmatter 格式

```yaml
---
name: skill-name
description: 清晰说明 [做什么] + [何时触发]。当用户需要 [场景A/B/C] 时使用此技能。
---
```

**description 要点**:
1. **做什么**: 技能的核心功能
2. **何时触发**: 明确列出使用场景 (这是触发机制的关键！)
3. **不要在 Body 中写 "何时使用"** —— Body 在触发后才加载

**示例**:
```yaml
description: |
  生成专业级 Draw.io 泳道图。使用 Python 脚本自动处理 XML 复杂性。
  当用户需要：(1) 创建业务流程图 (2) 生成审批流程 (3) 可视化多角色交互时使用。
```

### 3.2 Body 结构

推荐使用以下结构：

```markdown
# [Skill 名称]

## 🚀 快速开始
[最常用的使用方式，1-3 个代码示例]

## 📋 核心原则
[3-5 条必须遵守的规则]

## 📚 参考资源 (按需加载)
| 文档 | 内容 | 何时加载 |
|------|------|----------|
| [xxx.md](./references/xxx.md) | 描述 | 条件 |

## 🔧 [功能模块 A]
[具体指南]

## 🔧 [功能模块 B]
[具体指南]
```

**关键要点**:
- **500 行以内** —— 超过时拆分到 references/
- **使用祈使句** —— "执行"而非"应该执行"
- **提供导航** —— 告诉 Claude 何时加载哪个参考文件

---

## 四、Bundled Resources 规范

### 4.1 scripts/ - 可执行脚本

**何时使用**:
- 相同代码需要反复编写
- 需要确定性可靠性
- 复杂操作易出错

**示例结构**:
```
scripts/
├── drawio_builder.py    # 主要构建脚本
├── validate.py          # 验证脚本
└── requirements.txt     # 依赖声明
```

**最佳实践**:
- 脚本必须经过实际测试
- 提供清晰的使用说明
- 脚本可直接执行，无需加载到 context

### 4.2 references/ - 参考文档

**何时使用**:
- 详细的 API 文档
- 领域知识 (数据库 schema、业务规则)
- 框架/变体特定指南

**组织模式**:

```markdown
# Pattern 1: 按功能组织
references/
├── design-guidelines.md   # 设计相关
├── xml-syntax.md          # 语法相关
└── validation-rules.md    # 校验相关

# Pattern 2: 按领域组织 (多领域 Skill)
references/
├── finance.md
├── sales.md
└── product.md

# Pattern 3: 按框架组织 (多框架 Skill)
references/
├── aws.md
├── gcp.md
└── azure.md
```

**最佳实践**:
- 从 SKILL.md 直接链接 (一层深度)
- 超过 100 行的文件添加目录
- 避免信息重复 (SKILL.md 与 references 二选一)

### 4.3 assets/ - 输出资源

**何时使用**:
- 模板文件 (PPTX/DOCX 模板)
- 品牌资源 (Logo/字体/图标)
- 前端样板代码

**示例**:
```
assets/
├── template.pptx
├── logo.png
└── hello-world/
    ├── index.html
    └── styles.css
```

### 4.4 examples/ - 使用示例

**何时使用**:
- 展示完整工作流程
- 提供可复制的代码模板

**示例结构**:
```
examples/
├── bta_flow_example.py      # 代码示例 (如何使用)
└── bta_flow_example.drawio  # 输出参考 (期望结果)
```

**最佳实践**:
- **代码示例** → 教 AI/用户如何调用 scripts
- **输出参考** → 展示期望的最终输出效果
- 两者配合使用，让 AI 理解「输入→输出」的完整映射
- 如果输出是代码生成的，应同时提供生成脚本和生成结果

**选择原则**:

| Skill 类型 | examples 内容 |
|------------|---------------|
| 代码生成类 (如 drawio) | `.py` 脚本 + `.drawio` 输出 |
| 文档处理类 | `.py` 脚本 + 处理后文档 |
| 模板类 | 使用示例 + 期望输出 |

---

## 五、工作流模式

### 5.1 顺序工作流

在 SKILL.md 开头提供流程概览：

```markdown
## 工作流程

1. 分析表单 (运行 `analyze_form.py`)
2. 创建字段映射 (编辑 `fields.json`)
3. 验证映射 (运行 `validate_fields.py`)
4. 填充表单 (运行 `fill_form.py`)
5. 校验输出 (运行 `verify_output.py`)
```

### 5.2 条件工作流

使用清晰的分支结构：

```markdown
## 选择工作流

**创建新内容?** → 遵循 [创建工作流](#创建工作流)
**编辑现有内容?** → 遵循 [编辑工作流](#编辑工作流)

### 创建工作流
1. [步骤...]

### 编辑工作流
1. [步骤...]
```

---

## 六、输出模式

### 6.1 模板模式

为输出格式提供模板：

```markdown
## 报告结构

始终使用此模板:

# [分析标题]

## 执行摘要
[一段概述关键发现]

## 关键发现
- 发现1 + 支持数据
- 发现2 + 支持数据

## 建议
1. 具体可行的建议
```

### 6.2 示例模式

通过输入/输出对展示期望：

```markdown
## 提交信息格式

**示例 1:**
输入: 添加了 JWT 用户认证
输出:
​```
feat(auth): 实现基于 JWT 的认证

添加登录端点和 token 验证中间件
​```

**示例 2:**
输入: 修复了报告中日期显示错误
输出:
​```
fix(reports): 修正时区转换中的日期格式

在报告生成中统一使用 UTC 时间戳
​```
```

---

## 七、质量检查清单

### 发布前自检

- [ ] **Frontmatter 完整**: name + description 均已填写
- [ ] **description 包含触发条件**: 明确何时使用此 Skill
- [ ] **SKILL.md < 500 行**: 详细内容移至 references/
- [ ] **无信息重复**: 内容只在一处出现
- [ ] **脚本已测试**: 所有 scripts/ 中的代码可正常运行
- [ ] **资源引用正确**: 所有链接路径有效
- [ ] **无多余文件**: 无 README、CHANGELOG 等

### 常见问题

| 问题 | 解决方案 |
|------|----------|
| description 太模糊 | 添加具体触发场景 |
| SKILL.md 太长 | 拆分到 references/ |
| 脚本无法运行 | 添加依赖说明、实际测试 |
| 信息重复 | 合并到单一位置 |

---

## 八、完整示例

### 简单 Skill 示例

```
brand-guidelines/
├── SKILL.md
└── assets/
    └── logo.png
```

```yaml
# SKILL.md
---
name: brand-guidelines
description: 应用公司品牌颜色和字体。当需要品牌配色、视觉格式化或设计标准时使用。
---

# 品牌指南

## 颜色
- 主色: `#141413`
- 强调色: `#d97757`

## 字体
- 标题: Poppins
- 正文: Lora
```

### 复杂 Skill 示例

```
drawio-swimlane/
├── SKILL.md
├── scripts/
│   └── drawio_builder.py
├── references/
│   ├── design-guidelines.md
│   ├── xml-syntax.md
│   └── validation-rules.md
└── examples/
    ├── bta_flow_example.py       # 代码示例
    └── bta_flow_example.drawio   # 输出参考
```

详见 [drawio-swimlane](./skills-main/skills/drawio-swimlane/) 实际实现。

---

## 附录：Skill 创建流程

1. **理解需求** - 收集具体使用场景和示例
2. **规划内容** - 确定需要的 scripts/references/assets
3. **初始化** - 创建目录结构
4. **实现** - 编写脚本、参考文档
5. **编写 SKILL.md** - 遵循本规范
6. **测试** - 验证所有脚本和流程
7. **迭代** - 根据实际使用反馈优化

---

*本规范基于 Anthropic Agent Skills Spec 和官方 skill-creator 整理*
