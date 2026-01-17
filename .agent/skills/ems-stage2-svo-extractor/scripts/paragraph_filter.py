#!/usr/bin/env python3
"""
段落清理脚本 - SVO 提取预处理
只保留包含 "> **🤖 角色视角还原**" 标记的段落块
"""

import re
import argparse
from pathlib import Path


def extract_annotated_blocks(content: str) -> tuple[list[str], list[str]]:
    """
    提取有角色视角还原标记的段落块
    
    返回: (保留的段落块列表, 被过滤的段落块列表)
    """
    # 按 "---" 分隔符分割段落块
    blocks = re.split(r'\n---\n', content)
    
    kept = []
    filtered = []
    
    for block in blocks:
        block = block.strip()
        if not block:
            continue
        
        # 核心规则：检查是否包含角色视角还原标记
        if '> **🤖 角色视角还原**' in block:
            kept.append(block)
        elif '`[--]`' in block:
            # 明确标记为噪音的段落
            filtered.append(block)
        elif block.startswith('#'):
            # 保留标题和元数据
            kept.append(block)
        else:
            filtered.append(block)
    
    return kept, filtered


def reconstruct_document(blocks: list[str]) -> str:
    """
    重新组装文档，用 "---" 分隔段落块
    """
    return '\n\n---\n\n'.join(blocks)


def main():
    parser = argparse.ArgumentParser(
        description='清理与 SVO 提取无关的段落 (只保留有角色视角还原标记的段落)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  python paragraph_filter.py --input role_script.md --output cleaned.md
  python paragraph_filter.py --input role_script.md --show-filtered
  
清理规则:
  ✅ 保留: 包含 "> **🤖 角色视角还原**" 标记的段落
  ❌ 过滤: 标记为 "> `[--]`" 的调研噪音段落
  ❌ 过滤: 无角色视角还原的对话
        '''
    )
    parser.add_argument('--input', '-i', required=True, help='输入文件路径')
    parser.add_argument('--output', '-o', help='输出文件路径（不指定则打印到控制台）')
    parser.add_argument('--show-filtered', action='store_true', help='显示被过滤的段落')
    
    args = parser.parse_args()
    
    # 读取输入文件
    input_path = Path(args.input)
    if not input_path.exists():
        print(f"错误: 文件不存在 - {input_path}")
        return 1
    
    content = input_path.read_text(encoding='utf-8')
    
    # 执行过滤
    kept, filtered = extract_annotated_blocks(content)
    cleaned = reconstruct_document(kept)
    
    # 输出结果
    if args.output:
        output_path = Path(args.output)
        output_path.write_text(cleaned, encoding='utf-8')
        print(f"✅ 已保存到: {output_path}")
        print(f"   保留段落数: {len(kept)}")
        print(f"   过滤段落数: {len(filtered)}")
    else:
        print(cleaned)
    
    # 显示被过滤的内容
    if args.show_filtered and filtered:
        print("\n" + "=" * 50)
        print("📋 被过滤的段落:")
        print("=" * 50)
        for i, block in enumerate(filtered, 1):
            # 显示前100个字符
            preview = block[:100].replace('\n', ' ')
            print(f"\n[{i}] {preview}{'...' if len(block) > 100 else ''}")
    
    return 0


if __name__ == '__main__':
    exit(main())
