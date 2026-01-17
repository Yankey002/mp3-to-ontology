import pandas as pd
import os

# ==========================================
# 1. 定义数据结构 (Schema & Sample Data)
# ==========================================

# Sheet 1: 对象与属性 (Object & Properties)
df_objects = pd.DataFrame([
    # --- Expense Report ---
    {"对象名称 (Object)": "Expense Report (费用报告)", "属性名称": "报告ID", "属性ID (API Name)": "report_id", "数据类型": "String", "是否AI生成": "FALSE", "说明/逻辑": "[主键] 唯一标识符, 源自 ERP"},
    {"对象名称 (Object)": "Expense Report (费用报告)", "属性名称": "总金额", "属性ID (API Name)": "total_amount", "数据类型": "Double", "是否AI生成": "FALSE", "说明/逻辑": "聚合所有子项金额求和"},
    {"对象名称 (Object)": "Expense Report (费用报告)", "属性名称": "提交日期", "属性ID (API Name)": "submission_date", "数据类型": "Date", "是否AI生成": "FALSE", "说明/逻辑": "员工提交时间"},
    {"对象名称 (Object)": "Expense Report (费用报告)", "属性名称": "审批状态", "属性ID (API Name)": "status", "数据类型": "String", "是否AI生成": "FALSE", "说明/逻辑": "枚举: Draft, Pending, Approved, Rejected"},
    
    # --- Transaction ---
    {"对象名称 (Object)": "Transaction (交易明细)", "属性名称": "交易ID", "属性ID (API Name)": "transaction_id", "数据类型": "String", "是否AI生成": "FALSE", "说明/逻辑": "[主键]"},
    {"对象名称 (Object)": "Transaction (交易明细)", "属性名称": "消费金额", "属性ID (API Name)": "amount", "数据类型": "Double", "是否AI生成": "TRUE", "说明/逻辑": "OCR 从发票提取，置信度需 > 0.9"},
    {"对象名称 (Object)": "Transaction (交易明细)", "属性名称": "商户名称", "属性ID (API Name)": "merchant_name", "数据类型": "String", "是否AI生成": "TRUE", "说明/逻辑": "OCR 提取 + 实体清洗"},
    {"对象名称 (Object)": "Transaction (交易明细)", "属性名称": "费用科目", "属性ID (API Name)": "category", "数据类型": "String", "是否AI生成": "TRUE", "说明/逻辑": "LLM 根据商户名推断 (如 餐饮/交通)"},
    {"对象名称 (Object)": "Transaction (交易明细)", "属性名称": "欺诈风险分", "属性ID (API Name)": "fraud_risk_score", "数据类型": "Integer", "是否AI生成": "TRUE", "说明/逻辑": "0-100，由异常检测模型计算"},
    {"对象名称 (Object)": "Transaction (交易明细)", "属性名称": "发票图片链接", "属性ID (API Name)": "receipt_url", "数据类型": "String", "是否AI生成": "FALSE", "说明/逻辑": "指向对象存储"},

    # --- Employee ---
    {"对象名称 (Object)": "Employee (员工)", "属性名称": "员工工号", "属性ID (API Name)": "employee_id", "数据类型": "String", "是否AI生成": "FALSE", "说明/逻辑": "[主键]"},
    {"对象名称 (Object)": "Employee (员工)", "属性名称": "信用分", "属性ID (API Name)": "credit_score", "数据类型": "Integer", "是否AI生成": "TRUE", "说明/逻辑": "动态计算：初始100，违规扣分"},
    
    # --- Vendor ---
    {"对象名称 (Object)": "Vendor (供应商)", "属性名称": "供应商ID", "属性ID (API Name)": "vendor_id", "数据类型": "String", "是否AI生成": "FALSE", "说明/逻辑": "[主键]"},
    {"对象名称 (Object)": "Vendor (供应商)", "属性名称": "黑名单状态", "属性ID (API Name)": "is_blacklisted", "数据类型": "Boolean", "是否AI生成": "FALSE", "说明/逻辑": "合规部门维护"}
])

# Sheet 2: 链接拓扑 (Link Topology)
df_links = pd.DataFrame([
    {"源对象 (Source)": "Transaction", "关系动词 (Link ID)": "similar_to (相似于)", "目标对象 (Target)": "Transaction", "关系类型": "M:N", "业务含义": "[AI推断] 发现重复报销或拆单行为"},
    {"源对象 (Source)": "Vendor", "关系动词 (Link ID)": "shares_address (共享地址)", "目标对象 (Target)": "Employee", "关系类型": "M:N", "业务含义": "[AI推断] 利益冲突风险 (员工家属开店)"}
])

# Sheet 3: 动作与规则 (Actions & Rules)
df_actions = pd.DataFrame()

# Sheet 4: 逻辑与函数 (Logic & Functions)
df_logic = pd.DataFrame([
    {
        "逻辑名称": "费用科目分类 (AI)",
        "输入数据": "Transaction.merchant_name",
        "计算逻辑/Prompt": "'根据商户名称 {merchant_name}, 判断该消费属于 [餐饮/住宿/交通/办公用品/其他] 中的哪一类? 仅返回类别名称。'",
        "输出目标": "Transaction.category"
    },
    {
        "逻辑名称": "部门预算消耗计算",
        "输入数据": "部门ID, 本月所有 Approved 报告",
        "计算逻辑/Prompt": "Sum(Reports.total_amount) / Department.monthly_budget * 100",
        "输出目标": "Department.budget_usage_percent"
    },
    {
        "逻辑名称": "地址模糊匹配 (Entity Resolution)",
        "输入数据": "Vendor.address, Employee.home_address",
        "计算逻辑/Prompt": "使用 Levenshtein 距离算法计算相似度，若相似度 > 0.85 则建立 'shares_address' 链接",
        "输出目标": "创建新链接"
    }
])

# ==========================================
# 2. 生成 Excel 文件
# ==========================================

file_name = 'Ontology_Definition_Template_v1.xlsx'

# 使用 XlsxWriter 引擎以支持更好的格式化
with pd.ExcelWriter(file_name, engine='xlsxwriter') as writer:
    
    # 写入 Sheet
    df_objects.to_excel(writer, sheet_name='1_Object_Properties', index=False)
    df_links.to_excel(writer, sheet_name='2_Link_Topology', index=False)
    df_actions.to_excel(writer, sheet_name='3_Actions_Rules', index=False)
    df_logic.to_excel(writer, sheet_name='4_Logic_Functions', index=False)
    
    # 获取 workbook 和 worksheet 对象以应用格式
    workbook = writer.book
    
    # 定义表头格式 (加粗，背景色，边框)
    header_format = workbook.add_format({
        'bold': True,
        'text_wrap': True,
        'valign': 'top',
        'fg_color': '#D7E4BC', # 浅绿色背景
        'border': 1
    })
    
    # 定义普通单元格格式 (自动换行)
    cell_format = workbook.add_format({
        'text_wrap': True,
        'valign': 'top'
    })

    # 遍历每个 Sheet 进行格式调整
    for sheet_name in writer.sheets:
        worksheet = writer.sheets[sheet_name]
        df = None
        
        if sheet_name == '1_Object_Properties': df = df_objects
        elif sheet_name == '2_Link_Topology': df = df_links
        elif sheet_name == '3_Actions_Rules': df = df_actions
        elif sheet_name == '4_Logic_Functions': df = df_logic
        
        # 设置列宽
        for idx, col in enumerate(df.columns):
            # 根据列名长度和内容长度估算列宽
            max_len = max(
                df[col].astype(str).map(len).max(),
                len(col)
            ) + 2
            # 限制最大宽度，避免过宽
            worksheet.set_column(idx, idx, min(max_len, 50), cell_format)
            
            # 应用表头格式
            worksheet.write(0, idx, col, header_format)

print(f"成功生成文件: {os.path.abspath(file_name)}")
print("请在 Excel 中打开该文件，根据实际业务需求替换示例数据。")