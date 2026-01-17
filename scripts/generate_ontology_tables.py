"""
AI费控本体定义Excel表格生成脚本
基于 本体构建信息收集表格设计.md 文档生成标准化的Excel工作簿
"""

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

# 样式定义
HEADER_FONT = Font(bold=True, color='FFFFFF', size=11)
HEADER_FILL = PatternFill('solid', start_color='4472C4')
AI_FILL = PatternFill('solid', start_color='E2EFDA')  # 浅绿色标识AI字段
REQUIRED_FONT = Font(color='C00000', bold=True)
CENTER_ALIGN = Alignment(horizontal='center', vertical='center', wrap_text=True)
LEFT_ALIGN = Alignment(horizontal='left', vertical='center', wrap_text=True)
BORDER = Border(
    left=Side(style='thin'),
    right=Side(style='thin'),
    top=Side(style='thin'),
    bottom=Side(style='thin')
)

def apply_header_style(cell):
    cell.font = HEADER_FONT
    cell.fill = HEADER_FILL
    cell.alignment = CENTER_ALIGN
    cell.border = BORDER

def apply_cell_style(cell, is_ai=False, is_required=False):
    cell.alignment = LEFT_ALIGN
    cell.border = BORDER
    if is_ai:
        cell.fill = AI_FILL
    if is_required:
        cell.font = REQUIRED_FONT

def auto_adjust_column_width(ws):
    for column_cells in ws.columns:
        max_length = 0
        column = column_cells[0].column_letter
        for cell in column_cells:
            try:
                if cell.value:
                    max_length = max(max_length, len(str(cell.value)))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column].width = max(adjusted_width, 12)

def create_transaction_sheet(wb):
    """创建交易明细属性表 (3.1.1)"""
    ws = wb.create_sheet("交易明细属性表")
    
    headers = ["属性ID", "显示名称", "数据类型", "来源", "必填", "业务/技术逻辑描述"]
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        apply_header_style(cell)
    
    data = [
        ("transaction_id", "交易ID", "String", "System", "✅", "唯一主键，通常由源系统生成或UUID。"),
        ("report_id", "所属报告ID", "String", "Link", "✅", "外键，关联到Expense Report对象。"),
        ("incurred_date", "发生日期", "Date", "ERP/User", "✅", "实际消费日期。"),
        ("ocr_extracted_date", "OCR提取日期", "Date", "OCR", "", "AI从凭证图像中识别出的日期。"),
        ("date_match_flag", "日期匹配标识", "Boolean", "Logic", "", "比较incurred_date与ocr_extracted_date，不一致则为False，触发预警。"),
        ("total_amount", "总金额", "Double", "Coalesce", "✅", "最终入账金额。"),
        ("ocr_amount", "OCR识别金额", "Double", "OCR", "", "AI识别的原始金额。"),
        ("ocr_confidence", "OCR置信度", "Double", "OCR", "", "模型对金额识别的置信度 (0.0-1.0)。若低于阈值（如0.8），系统自动触发人工复核任务。"),
        ("currency_code", "币种", "String", "ERP/OCR", "✅", "ISO 4217代码 (如CNY, USD)。"),
        ("merchant_raw_text", "商户原始文本", "String", "OCR", "", "OCR从发票抬头提取的非标准化文本。"),
        ("merchant_normalized_id", "标准商户ID", "String", "Entity Linking", "", "通过NLP实体链接模型映射到的标准供应商ID。"),
        ("expense_category", "费用科目", "String", "NLP Classifier", "✅", "AI基于商户名和上下文预测的科目代码。"),
        ("category_pred_score", "分类预测分", "Double", "NLP Classifier", "", "分类模型的Softmax输出概率。低分值提示可能分类错误。"),
        ("fraud_risk_score", "欺诈风险分", "Integer", "ML Model", "", "综合风险评分 (0-1000)，如JP Morgan ACS评分逻辑。"),
        ("anomaly_vector_id", "异常向量ID", "String", "Anomaly Detection", "", "指向Anomaly Event对象的链接，用于深度的向量空间分析。"),
        ("policy_violation_tags", "违规标签", "Array", "Rule Engine", "", "具体的违规类型列表（如 Duplicate_Submission, Weekend_Spend）。"),
        ("image_uri", "凭证图片路径", "String", "System", "", "原始凭证在对象存储中的位置。"),
    ]
    
    ai_sources = ["OCR", "Entity Linking", "NLP Classifier", "ML Model", "Anomaly Detection"]
    
    for row_idx, row_data in enumerate(data, 2):
        is_ai = row_data[3] in ai_sources
        is_required = row_data[4] == "✅"
        for col_idx, value in enumerate(row_data, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            apply_cell_style(cell, is_ai=is_ai, is_required=(is_required and col_idx == 5))
    
    auto_adjust_column_width(ws)
    return ws

def create_vendor_sheet(wb):
    """创建供应商属性表 (3.2)"""
    ws = wb.create_sheet("供应商属性表")
    
    headers = ["属性ID", "显示名称", "数据类型", "描述与AI应用"]
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        apply_header_style(cell)
    
    data = [
        ("vendor_id", "供应商ID", "String", "唯一标识。"),
        ("normalized_name", "标准名称", "String", "清洗后的官方名称。"),
        ("alias_list", "别名列表", "Array", "历史上识别到的该供应商的所有变体名称，用于增强OCR匹配率。"),
        ("risk_tier", "风险等级", "String", "枚举值：Low, Medium, High, Blacklisted。基于外部黑名单库和内部历史交易行为计算。"),
        ("avg_spend_transaction", "平均单笔交易额", "Double", "统计基线，用于判断某笔新交易金额是否异常。"),
        ("geo_location", "地理位置", "Geohash", "用于校验交易发生地与员工出差地是否匹配。"),
    ]
    
    for row_idx, row_data in enumerate(data, 2):
        for col_idx, value in enumerate(row_data, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            apply_cell_style(cell)
    
    auto_adjust_column_width(ws)
    return ws

def create_employee_sheet(wb):
    """创建员工对象属性表 (3.3)"""
    ws = wb.create_sheet("员工对象属性表")
    
    headers = ["属性ID", "显示名称", "数据类型", "计算逻辑/描述"]
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        apply_header_style(cell)
    
    data = [
        ("employee_id", "员工ID", "String", "唯一标识。"),
        ("internal_credit_score", "内部信用分", "Integer", "初始分100。每次合规报销+1，违规-5，发现欺诈-50。"),
        ("personal_whitelist_patterns", "个人白名单模式", "Array", "存储员工申诉成功后的特征模式，用于减少误报。"),
        ("historical_violation_count", "历史违规次数", "Integer", "累计违规次数统计。"),
        ("approval_threshold", "审批阈值", "String", "基于信用分动态计算：>90极速报销，<60全人工复核。"),
    ]
    
    for row_idx, row_data in enumerate(data, 2):
        for col_idx, value in enumerate(row_data, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            apply_cell_style(cell)
    
    auto_adjust_column_width(ws)
    return ws

def create_action_logic_sheet(wb):
    """创建动作逻辑定义表 (6.3)"""
    ws = wb.create_sheet("动作逻辑定义表")
    
    headers = ["动作ID", "显示名", "目标对象", "触发条件", "必填参数", "副作用"]
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        apply_header_style(cell)
    
    data = [
        ("manual_review", "人工复核", "Transaction", "ocr_confidence < 0.8 OR fraud_score > 500", "decision, comment", "1. 记录审计日志\n2. 如果拒绝，发送邮件给员工。"),
        ("system_auto_approve", "系统自动批准", "Report", "所有子交易均为低风险且预算充足", "None (System)", "1. 调用ERP付款API\n2. 更新payment_status。"),
        ("intelligent_auto_approve", "智能审批", "Expense Report", "fraud_risk_score < 100 AND ocr_confidence > 0.95 AND internal_credit_score > 80", "None", "1. 生成会计凭证\n2. 触发付款指令\n3. 发送通知给员工。"),
        ("flag_false_positive", "标记误报", "Transaction", "员工申诉 AND 经理确认", "appeal_reason, manager_decision", "1. 更新个人白名单\n2. 调整异常检测阈值。"),
    ]
    
    for row_idx, row_data in enumerate(data, 2):
        for col_idx, value in enumerate(row_data, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            apply_cell_style(cell)
    
    auto_adjust_column_width(ws)
    ws.row_dimensions[2].height = 40
    ws.row_dimensions[3].height = 40
    ws.row_dimensions[4].height = 50
    ws.row_dimensions[5].height = 40
    return ws

def create_object_overview_sheet(wb):
    """创建对象概览表 (6.1)"""
    ws = wb.create_sheet("对象概览表")
    
    headers = ["属性", "描述"]
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        apply_header_style(cell)
    
    objects = [
        ("费用报告 (Expense Report)", [
            ("Object ID", "expense_report"),
            ("Display Name", "费用报告"),
            ("Description", "聚合员工单次报销周期的所有费用明细，作为审批流的主体对象。"),
            ("Data Source", "ERP System (SAP/Oracle) + OCR Engine"),
            ("Primary Key", "report_id"),
        ]),
        ("交易明细 (Transaction Line Item)", [
            ("Object ID", "transaction_line_item"),
            ("Display Name", "交易明细"),
            ("Description", "最小费控单元，承载了最丰富的AI属性。"),
            ("Data Source", "OCR + NLP + ML Models"),
            ("Primary Key", "transaction_id"),
        ]),
        ("供应商 (Vendor)", [
            ("Object ID", "vendor"),
            ("Display Name", "供应商"),
            ("Description", "商家主数据，包含经过实体解析后的标准名称。"),
            ("Data Source", "ERP Master Data + Entity Resolution"),
            ("Primary Key", "vendor_id"),
        ]),
        ("员工 (Employee)", [
            ("Object ID", "employee"),
            ("Display Name", "员工"),
            ("Description", "费用产生者，包含信用评分和历史违规记录。"),
            ("Data Source", "HR System"),
            ("Primary Key", "employee_id"),
        ]),
    ]
    
    current_row = 2
    for obj_name, properties in objects:
        # 对象名称行
        cell = ws.cell(row=current_row, column=1, value=obj_name)
        cell.font = Font(bold=True, size=12, color='305496')
        ws.merge_cells(start_row=current_row, start_column=1, end_row=current_row, end_column=2)
        current_row += 1
        
        for prop_name, prop_value in properties:
            ws.cell(row=current_row, column=1, value=prop_name).border = BORDER
            ws.cell(row=current_row, column=2, value=prop_value).border = BORDER
            current_row += 1
        
        current_row += 1  # 空行分隔
    
    ws.column_dimensions['A'].width = 20
    ws.column_dimensions['B'].width = 60
    return ws

def create_property_spec_sheet(wb):
    """创建属性详细规约表 (6.2)"""
    ws = wb.create_sheet("属性详细规约表")
    
    headers = ["属性ID", "显示名", "数据类型", "来源", "AI置信度字段", "验证规则", "描述"]
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        apply_header_style(cell)
    
    data = [
        ("vendor_name", "供应商名称", "String", "OCR", "vendor_ocr_conf", "Not Null", "原始凭证上的商户名文本。"),
        ("vendor_category", "供应商类别", "String", "ML Classifier", "category_pred_conf", "Enum: [餐饮, 交通...]", "AI推断的消费类别。"),
        ("tax_amount", "税额", "Double", "ERP Integration", "N/A", "tax < total", "增值税额。"),
        ("is_duplicate", "重复标记", "Boolean", "Anomaly Logic", "N/A", "N/A", "系统检测到重复报销时设为True。"),
        ("fraud_risk_level", "欺诈风险等级", "String", "Risk Model", "fraud_score", "Enum: [Low, High]", "基于分数的风险分层。"),
    ]
    
    ai_sources = ["OCR", "ML Classifier", "Anomaly Logic", "Risk Model"]
    
    for row_idx, row_data in enumerate(data, 2):
        is_ai = row_data[3] in ai_sources
        for col_idx, value in enumerate(row_data, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            apply_cell_style(cell, is_ai=is_ai)
    
    auto_adjust_column_width(ws)
    return ws

def create_domain_overview_sheet(wb):
    """创建核心对象拓扑域概览表"""
    ws = wb.create_sheet("核心对象拓扑域")
    
    headers = ["域名称", "域英文名", "包含对象", "描述"]
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        apply_header_style(cell)
    
    data = [
        ("交易与凭证域", "Transaction & Evidence Domain", "费用报告、交易明细、原始凭证、支付指令", "费控本体的核心，记录资金流动的原子单位。"),
        ("组织与控制域", "Organization & Control Domain", "员工、成本中心、预算项目、合规策略", "定义费用的归属和规则。"),
        ("外部实体域", "External Entity Domain", "供应商、金融机构", "定义交易对手方。"),
        ("智能分析域", "Intelligence & Analytics Domain", "异常检测事件、消费模式、欺诈风险画像", "AI费控特有的域，存储算法输出的中间结果。"),
    ]
    
    for row_idx, row_data in enumerate(data, 2):
        for col_idx, value in enumerate(row_data, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            apply_cell_style(cell)
    
    auto_adjust_column_width(ws)
    return ws

def main():
    wb = Workbook()
    # 删除默认的空白工作表
    default_sheet = wb.active
    
    # 创建所有工作表
    create_domain_overview_sheet(wb)
    create_object_overview_sheet(wb)
    create_transaction_sheet(wb)
    create_vendor_sheet(wb)
    create_employee_sheet(wb)
    create_property_spec_sheet(wb)
    create_action_logic_sheet(wb)
    
    # 删除默认工作表
    wb.remove(default_sheet)
    
    # 保存文件
    output_path = "output/本体构建信息收集表格.xlsx"
    import os
    os.makedirs("output", exist_ok=True)
    wb.save(output_path)
    print(f"Excel文件已生成: {output_path}")

if __name__ == "__main__":
    main()
