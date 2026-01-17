#!/usr/bin/env python
"""
本体格式化脚本 (Stage 3 版) - 将 Stage 3 生成的 JSON 转换为 Excel 交付物
适配: objects, logic_rules, action_types 结构

使用方式:
    python json_to_excel.py --input ../examples/sample_ontology_output.json --output ./ontology_output.xlsx
"""

import argparse
import json
import logging
import os
import sys
import re
from typing import List, Optional, Union, Dict, Any
from dataclasses import dataclass, field

# 尝试导入 pandas
try:
    import pandas as pd
except ImportError:
    print("错误: 需要安装 pandas 和 openpyxl 库")
    print("请运行: pip install pandas openpyxl")
    sys.exit(1)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# --- 数据结构定义 ---

@dataclass
class ObjectProperty:
    name: str
    type: str
    description: Optional[str] = None
    required: bool = False
    is_foreign_key: bool = False
    references: Optional[str] = None

@dataclass
class BusinessRule:
    rule_id: str
    display_name: str
    description: str
    logic_expression: str
    severity: Optional[str] = None
    type: Optional[str] = None
    on_violation: Optional[str] = None

@dataclass
class ActionType:
    action_type: str
    display_name: str
    performed_by: str
    description: Optional[str] = None
    precondition: Optional[str] = None
    postcondition: Optional[str] = None
    inputs: List[str] = field(default_factory=list)

@dataclass
class BusinessObject:
    object_type: str
    display_name: str
    description: str
    primary_key: str
    category: Optional[str] = None
    relationship_notes: Optional[str] = None
    lifecycle: List[str] = field(default_factory=list)
    properties: List[ObjectProperty] = field(default_factory=list)
    # 动态关联的动作和规则
    related_actions: List[ActionType] = field(default_factory=list)
    related_rules: List[BusinessRule] = field(default_factory=list)

@dataclass
class Ontology:
    objects: List[BusinessObject]
    logic_rules: List[BusinessRule]
    action_types: List[ActionType]

# --- 加载与解析逻辑 ---

def load_ontology(file_path: str) -> Ontology:
    """加载 Stage 3 格式的 JSON"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # 1. 解析 Global Action Types
        all_actions = []
        for a in data.get('action_types', []):
            all_actions.append(ActionType(
                action_type=a.get('action_type', ''),
                display_name=a.get('display_name', ''),
                performed_by=a.get('performed_by', 'Unknown'),
                description=a.get('description'),
                precondition=a.get('precondition'),
                postcondition=a.get('postcondition'),
                inputs=a.get('inputs', [])
            ))

        # 2. 解析 Global Logic Rules
        all_rules = []
        for r in data.get('logic_rules', []):
            all_rules.append(BusinessRule(
                rule_id=r.get('rule_id', ''),
                display_name=r.get('display_name', ''),
                description=r.get('description', ''),
                logic_expression=r.get('logic_expression', ''),
                severity=r.get('severity'),
                type=r.get('type'),
                on_violation=r.get('on_violation')
            ))

        # 3. 解析 Objects
        objects = []
        for obj_data in data.get('objects', []):
            # Parse Properties
            props = []
            for p in obj_data.get('properties', []):
                props.append(ObjectProperty(
                    name=p.get('name', ''),
                    type=p.get('type', 'String'),
                    description=p.get('description'),
                    required=p.get('required', False),
                    is_foreign_key=p.get('is_foreign_key', False),
                    references=p.get('references')
                ))

            formatted_obj = BusinessObject(
                object_type=obj_data.get('object_type', 'Unknown'),
                display_name=obj_data.get('display_name', ''),
                description=obj_data.get('description', ''),
                primary_key=obj_data.get('primary_key', ''),
                category=obj_data.get('category'),
                relationship_notes=obj_data.get('relationship_notes'),
                lifecycle=obj_data.get('lifecycle', []),
                properties=props
            )

            # 关联 Actions (根据 performed_by 或 inputs)
            # 简单策略: 如果 performed_by 包含 object_type (如 "Employee"), 则关联
            # 或者 inputs 包含 object_type
            for action in all_actions:
                # 检查执行者
                if formatted_obj.object_type in action.performed_by:
                    formatted_obj.related_actions.append(action)
                # 检查输入参数
                elif any(formatted_obj.object_type in inp for inp in action.inputs):
                     # 可选: 标记为被操作对象
                     pass

            # 关联 Rules (根据 logic_expression)
            for rule in all_rules:
                if rule.logic_expression and formatted_obj.object_type in rule.logic_expression:
                    formatted_obj.related_rules.append(rule)

            objects.append(formatted_obj)

        return Ontology(objects=objects, logic_rules=all_rules, action_types=all_actions)

    except Exception as e:
        logging.error(f"加载 JSON 失败: {e}")
        raise

# --- 格式化输出逻辑 ---

def format_property_text(p: ObjectProperty) -> str:
    header = f"- {p.name} ({p.type})"
    if p.required:
        header += " *"
    if p.is_foreign_key:
        header += f" [FK -> {p.references}]"
    
    if p.description:
        return f"{header}\n  {p.description}"
    return header

def format_action_text(a: ActionType) -> str:
    header = f"- {a.display_name} ({a.action_type})"
    details = []
    if a.description: details.append(f"  说明: {a.description}")
    if a.precondition: details.append(f"  前置: {a.precondition}")
    if a.postcondition: details.append(f"  后置: {a.postcondition}")
    return title_join(header, details)

def format_rule_text(r: BusinessRule) -> str:
    header = f"- {r.display_name} ({r.rule_id})"
    details = []
    if r.description: details.append(f"  说明: {r.description}")
    if r.logic_expression: details.append(f"  逻辑: {r.logic_expression}")
    return title_join(header, details)

def title_join(title, details):
    if not details: return title
    return title + "\n" + "\n".join(details)

def start_excel_generation(ontology: Ontology, output_path: str):
    """生成包含多个 Sheet 的 Excel"""
    
    # Sheet 1: 业务对象定义 (核心 Sheet)
    obj_rows = []
    for obj in ontology.objects:
        # 基本信息增强
        desc = obj.description
        if obj.relationship_notes:
            desc += f"\n\n[关系]\n{obj.relationship_notes}"
        if obj.category:
            desc += f"\n\n[分类] {obj.category}"
        if obj.lifecycle:
            desc += f"\n[生命周期] {' -> '.join(obj.lifecycle)}"

        obj_rows.append({
            "对象类型 (Type)": obj.object_type,
            "显示名 (Name)": obj.display_name,
            "对象描述": desc,
            "主键": obj.primary_key,
            "属性列表": "\n\n".join([format_property_text(p) for p in obj.properties]),
            "关联动作 (Actions)": "\n\n".join([format_action_text(a) for a in obj.related_actions]),
            "关联规则 (Rules)": "\n\n".join([format_rule_text(r) for r in obj.related_rules])
        })
    
    df_objects = pd.DataFrame(obj_rows)

    # Sheet 2: 全局规则库
    rule_rows = []
    for r in ontology.logic_rules:
        rule_rows.append({
            "规则ID": r.rule_id,
            "名称": r.display_name,
            "描述": r.description,
            "逻辑表达式": r.logic_expression,
            "严重度": r.severity,
            "类型": r.type,
            "违规处理": r.on_violation
        })
    df_rules = pd.DataFrame(rule_rows)

    # Sheet 3: 全局动作库
    action_rows = []
    for a in ontology.action_types:
        action_rows.append({
            "动作ID": a.action_type,
            "名称": a.display_name,
            "执行者": a.performed_by,
            "描述": a.description,
            "输入参数": str(a.inputs),
            "前置条件": a.precondition,
            "后置影响": a.postcondition
        })
    df_actions = pd.DataFrame(action_rows)

    # 写入 Excel
    os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        df_objects.to_excel(writer, sheet_name='业务对象', index=False)
        df_rules.to_excel(writer, sheet_name='全局规则库', index=False)
        df_actions.to_excel(writer, sheet_name='全局动作库', index=False)
        
        # 样式调整
        from openpyxl.utils import get_column_letter
        from openpyxl.styles import Alignment
        
        for sheet_name in ['业务对象', '全局规则库', '全局动作库']:
            ws = writer.sheets[sheet_name]
            for col_idx, col_cells in enumerate(ws.columns, start=1):
                # 简单列宽设置
                ws.column_dimensions[get_column_letter(col_idx)].width = 30
                for cell in col_cells:
                    cell.alignment = Alignment(wrap_text=True, vertical='top')

    logging.info(f"✅ Excel 已生成: {output_path}")

def main():
    parser = argparse.ArgumentParser(description="Stage 3 JSON to Excel Converter")
    parser.add_argument("--input", "-i", required=True, help="Input JSON file")
    parser.add_argument("--output", "-o", default="ontology.xlsx", help="Output Excel file")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"File not found: {args.input}")
        sys.exit(1)

    ontology = load_ontology(args.input)
    start_excel_generation(ontology, args.output)

if __name__ == "__main__":
    main()
