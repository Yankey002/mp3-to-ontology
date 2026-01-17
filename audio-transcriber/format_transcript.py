"""
格式化转写结果为易读的对话记录
================================
将 FunASR 的 JSON 输出转换为多种格式：
- Markdown 对话记录（带时间戳）
- SRT 字幕文件
- 按说话人统计
"""

import json
import sys
from pathlib import Path
from datetime import timedelta


def format_timestamp(seconds: float) -> str:
    """将秒数转换为 HH:MM:SS 格式"""
    td = timedelta(seconds=seconds)
    total_seconds = int(td.total_seconds())
    hours, remainder = divmod(total_seconds, 3600)
    minutes, secs = divmod(remainder, 60)
    ms = int((seconds - int(seconds)) * 1000)
    
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    else:
        return f"{minutes:02d}:{secs:02d}"


def format_srt_timestamp(seconds: float) -> str:
    """将秒数转换为 SRT 字幕格式 HH:MM:SS,mmm"""
    td = timedelta(seconds=seconds)
    total_seconds = int(td.total_seconds())
    hours, remainder = divmod(total_seconds, 3600)
    minutes, secs = divmod(remainder, 60)
    ms = int((seconds - int(seconds)) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"


def merge_consecutive_segments(segments: list, merge_threshold: float = 1.0) -> list:
    """
    合并连续的同一说话人的短句段落
    merge_threshold: 间隔小于此秒数的连续段落会被合并
    """
    if not segments:
        return []
    
    merged = []
    current = {
        "speaker_id": segments[0]["speaker_id"],
        "texts": [segments[0]["text"]],
        "start": segments[0]["start"],
        "end": segments[0]["end"],
    }
    
    for seg in segments[1:]:
        # 如果是同一说话人且间隔小于阈值，合并
        gap = seg["start"] - current["end"]
        if seg["speaker_id"] == current["speaker_id"] and gap < merge_threshold:
            current["texts"].append(seg["text"])
            current["end"] = seg["end"]
        else:
            # 保存当前段落，开始新段落
            merged.append({
                "speaker_id": current["speaker_id"],
                "text": "".join(current["texts"]),
                "start": current["start"],
                "end": current["end"],
                "duration": current["end"] - current["start"],
            })
            current = {
                "speaker_id": seg["speaker_id"],
                "texts": [seg["text"]],
                "start": seg["start"],
                "end": seg["end"],
            }
    
    # 保存最后一个段落
    merged.append({
        "speaker_id": current["speaker_id"],
        "text": "".join(current["texts"]),
        "start": current["start"],
        "end": current["end"],
        "duration": current["end"] - current["start"],
    })
    
    return merged


def generate_markdown(segments: list, title: str = "访谈记录") -> str:
    """生成 Markdown 格式的对话记录"""
    lines = []
    lines.append(f"# {title}\n")
    lines.append(f"> 生成时间：自动转写\n")
    lines.append(f"> 总时长：{format_timestamp(segments[-1]['end'] if segments else 0)}\n")
    
    # 统计说话人
    speakers = {}
    for seg in segments:
        spk = seg["speaker_id"]
        if spk not in speakers:
            speakers[spk] = {"count": 0, "duration": 0}
        speakers[spk]["count"] += 1
        speakers[spk]["duration"] += seg["duration"]
    
    lines.append("\n## 📊 说话人统计\n")
    lines.append("| 说话人 | 发言次数 | 总时长 |")
    lines.append("|--------|---------|--------|")
    for spk, stats in sorted(speakers.items()):
        lines.append(f"| {spk} | {stats['count']} | {format_timestamp(stats['duration'])} |")
    
    lines.append("\n---\n")
    lines.append("## 📝 对话记录\n")
    
    current_speaker = None
    for seg in segments:
        timestamp = format_timestamp(seg["start"])
        speaker = seg["speaker_id"]
        text = seg["text"]
        
        # 说话人变化时添加分隔
        if speaker != current_speaker:
            lines.append(f"\n### 【{speaker}】\n")
            current_speaker = speaker
        
        lines.append(f"**[{timestamp}]** {text}\n")
    
    return "\n".join(lines)


def generate_srt(segments: list) -> str:
    """生成 SRT 字幕格式"""
    lines = []
    for i, seg in enumerate(segments, 1):
        start_ts = format_srt_timestamp(seg["start"])
        end_ts = format_srt_timestamp(seg["end"])
        speaker = seg["speaker_id"]
        text = seg["text"]
        
        lines.append(str(i))
        lines.append(f"{start_ts} --> {end_ts}")
        lines.append(f"[{speaker}] {text}")
        lines.append("")
    
    return "\n".join(lines)


def generate_plain_text(segments: list) -> str:
    """生成纯文本对话格式"""
    lines = []
    current_speaker = None
    
    for seg in segments:
        speaker = seg["speaker_id"]
        text = seg["text"]
        
        if speaker != current_speaker:
            if current_speaker is not None:
                lines.append("")
            lines.append(f"【{speaker}】")
            current_speaker = speaker
        
        lines.append(text)
    
    return "\n".join(lines)


def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description="格式化 FunASR 转写结果为多种格式 (Markdown/SRT/TXT)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
    python format_transcript.py -i transcript.json
    python format_transcript.py -i data.json -o ./output --title "会议记录"
    python format_transcript.py -i data.json --merge-threshold 3.0
        """
    )
    parser.add_argument(
        "--input", "-i",
        required=True,
        help="输入 JSON 文件路径 (FunASR 转写结果)"
    )
    parser.add_argument(
        "--output", "-o",
        default=None,
        help="输出目录 (默认: 与输入文件同目录)"
    )
    parser.add_argument(
        "--title", "-t",
        default=None,
        help="文档标题 (默认: 使用输入文件名)"
    )
    parser.add_argument(
        "--merge-threshold",
        type=float,
        default=2.0,
        help="合并阈值：间隔小于此秒数的连续段落会被合并 (默认: 2.0)"
    )
    parser.add_argument(
        "--formats",
        default="md,srt,txt",
        help="输出格式，逗号分隔 (默认: md,srt,txt)"
    )
    
    args = parser.parse_args()
    
    # 解析输入文件
    input_file = Path(args.input)
    if not input_file.exists():
        print(f"❌ 文件不存在: {input_file}")
        sys.exit(1)
    
    # 解析输出目录
    output_dir = Path(args.output) if args.output else input_file.parent
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 解析标题
    title = args.title if args.title else input_file.stem.replace("_transcript", "")
    
    # 解析输出格式
    formats = [f.strip().lower() for f in args.formats.split(",")]
    
    print(f"📂 读取文件: {input_file}")
    
    with open(input_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    segments = data.get("segments", [])
    print(f"📊 原始段落数: {len(segments)}")
    
    # 合并连续的短句
    merged_segments = merge_consecutive_segments(segments, merge_threshold=args.merge_threshold)
    print(f"📊 合并后段落数: {len(merged_segments)}")
    
    # 基础文件名
    base_name = input_file.stem.replace("_transcript", "")
    
    # 生成各种格式
    if "md" in formats:
        md_content = generate_markdown(merged_segments, title)
        md_file = output_dir / f"{base_name}_对话记录.md"
        with open(md_file, "w", encoding="utf-8") as f:
            f.write(md_content)
        print(f"✅ Markdown 对话记录: {md_file}")
    
    if "srt" in formats:
        srt_content = generate_srt(merged_segments)
        srt_file = output_dir / f"{base_name}.srt"
        with open(srt_file, "w", encoding="utf-8") as f:
            f.write(srt_content)
        print(f"✅ SRT 字幕文件: {srt_file}")
    
    if "txt" in formats:
        txt_content = generate_plain_text(merged_segments)
        txt_file = output_dir / f"{base_name}_纯文本.txt"
        with open(txt_file, "w", encoding="utf-8") as f:
            f.write(txt_content)
        print(f"✅ 纯文本文件: {txt_file}")
    
    # 打印统计信息
    print("\n" + "=" * 50)
    print("📊 说话人统计")
    print("=" * 50)
    
    speakers = {}
    for seg in merged_segments:
        spk = seg["speaker_id"]
        if spk not in speakers:
            speakers[spk] = {"count": 0, "duration": 0}
        speakers[spk]["count"] += 1
        speakers[spk]["duration"] += seg["duration"]
    
    for spk, stats in sorted(speakers.items()):
        print(f"  {spk}: {stats['count']} 次发言, 总时长 {format_timestamp(stats['duration'])}")
    
    print("\n🎉 格式化完成！")


if __name__ == "__main__":
    main()

