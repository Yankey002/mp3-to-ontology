"""
拆分财务专访-田芳转录文件为7个流程部分
根据7大流程: BTA, CAA, ECT, ECA, OEP, OES, OEO
"""

from pathlib import Path
import re

# 源文件路径
SOURCE_FILE = Path(r"D:\Projects\app\语音转实体应用\transcripts_spk\财务专访-田芳\财务专访-田芳-260113x_对话记录.md")
OUTPUT_DIR = SOURCE_FILE.parent

# 定义拆分段落 (行号范围, 基于实际内容分析)
# 格式: (文件后缀, 开始行, 结束行, 流程名称, 中文描述)
SEGMENTS = [
    ("Part1_BTA", 22, 591, "BTA", "出差申请流程"),           # 从对话记录开始到BT结束
    ("Part2_ECT_ECA", 591, 1109, "ECT/ECA", "差旅费用报销流程"),  # EC/ECT报销部分
    ("Part3_CAA", 1109, 1490, "CAA", "其他借款申请流程"),       # CAA借款部分
    ("Part4_OEP", 1490, 2098, "OEP", "对员工付款流程"),         # OEP员工报销部分
    ("Part5_OES", 2098, 2550, "OES", "对供应商付款流程"),       # OES对公支付部分
    ("Part6_OEO", 2550, 3050, "OEO", "项目采购与分包付款流程"),   # OEO分包付款部分
    ("Part7_Summary", 3050, 9999, "总结", "总结与问答"),        # 结束部分
]

def create_header(title: str, description: str, original_header: str) -> str:
    """创建分段文件的头部"""
    return f"""# 财务专访-田芳-260113x_{title}

> 来源：财务专访-田芳-260113x_对话记录.md
> 流程：{description}

---

## 📝 对话记录

"""

def read_file_lines(filepath: Path) -> list[str]:
    """读取文件所有行"""
    with open(filepath, 'r', encoding='utf-8') as f:
        return f.readlines()

def write_segment(output_path: Path, header: str, lines: list[str]):
    """写入分段文件"""
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(header)
        f.writelines(lines)
    print(f"✅ 已创建: {output_path.name} ({len(lines)} 行)")

def main():
    print(f"📂 源文件: {SOURCE_FILE}")
    print(f"📁 输出目录: {OUTPUT_DIR}")
    print("=" * 50)
    
    if not SOURCE_FILE.exists():
        print(f"❌ 源文件不存在: {SOURCE_FILE}")
        return
    
    # 读取所有行
    all_lines = read_file_lines(SOURCE_FILE)
    total_lines = len(all_lines)
    print(f"📊 总行数: {total_lines}")
    print()
    
    # 处理每个段落
    for suffix, start_line, end_line, process_code, description in SEGMENTS:
        # 调整行号 (1-indexed to 0-indexed)
        start_idx = start_line - 1
        end_idx = min(end_line - 1, total_lines)
        
        if start_idx >= total_lines:
            print(f"⚠️ 跳过 {suffix}: 开始行 {start_line} 超出总行数 {total_lines}")
            continue
        
        # 提取行
        segment_lines = all_lines[start_idx:end_idx]
        
        # 创建头部
        header = create_header(suffix, f"{process_code} - {description}", "")
        
        # 输出文件路径
        output_path = OUTPUT_DIR / f"财务专访-田芳-260113x_{suffix}.md"
        
        # 写入文件
        write_segment(output_path, header, segment_lines)
    
    print()
    print("🎉 拆分完成！")
    print(f"📁 输出目录: {OUTPUT_DIR}")

if __name__ == "__main__":
    main()
