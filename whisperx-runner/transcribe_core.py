#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
WhisperX Runner (Local, JSON Output)
Optimized for RTX 5070 Ti 12GB
With Speaker Diarization support
"""
import argparse
import gc
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Optional

os.environ.setdefault("TRANSFORMERS_NO_TORCHVISION", "1")

# --- Configuration ---
def get_hf_token():
    """从环境变量或 HuggingFace 本地登录缓存获取 HuggingFace Token。"""
    token = os.environ.get("HF_TOKEN") or os.environ.get("HUGGINGFACE_HUB_TOKEN")
    if token:
        return token
    try:
        from huggingface_hub import HfFolder
        return HfFolder.get_token()
    except Exception:
        return None

HF_TOKEN = get_hf_token()

MODEL_SIZE = "large-v3"
COMPUTE_TYPE = "float16" 
BATCH_SIZE = 16          # Reduced for stability
LANGUAGE = "zh"

# --- Helper Functions ---
def clear_gpu_memory():
    """清理 GPU/CPU 侧缓存，避免长音频转写过程中显存持续增长。"""
    try:
        import torch

        if torch.cuda.is_available():
            torch.cuda.empty_cache()
    except Exception:
        pass
    gc.collect()

def format_timestamp(seconds: float) -> str:
    """将秒数转换为 HH:MM:SS 或 MM:SS 格式。"""
    from datetime import timedelta

    td = timedelta(seconds=float(seconds))
    total_seconds = int(td.total_seconds())
    hours, remainder = divmod(total_seconds, 3600)
    minutes, secs = divmod(remainder, 60)
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"

def parse_temperatures(value: str) -> list[float]:
    """将 temperatures 参数解析为 float 列表，支持逗号分隔与空格分隔。"""
    raw = (value or "").strip()
    if not raw:
        return []
    parts = [p.strip() for p in raw.replace(" ", ",").split(",") if p.strip()]
    return [float(p) for p in parts]

def load_text_file(file_path: str) -> str:
    """读取文本文件内容并返回去除首尾空白后的字符串。"""
    with open(file_path, "r", encoding="utf-8") as f:
        return (f.read() or "").strip()

def normalize_hotwords(value: str) -> str:
    """将 hotwords 规范化为逗号分隔、无多余空白的字符串。"""
    raw = (value or "").strip()
    if not raw:
        return ""
    parts = [p.strip() for p in raw.replace("，", ",").split(",") if p.strip()]
    return ",".join(parts)

def is_ascii_alnum(ch: str) -> bool:
    """判断字符是否为 ASCII 字母/数字。"""
    if not ch:
        return False
    return ch.isascii() and ch.isalnum()

def smart_join_texts(texts: list[str]) -> str:
    """拼接多段文本，尽量避免英文/数字在段落边界粘连。"""
    merged: list[str] = []
    for raw in texts:
        text = (raw or "").strip()
        if not text:
            continue
        if merged:
            prev = merged[-1]
            if prev and is_ascii_alnum(prev[-1]) and is_ascii_alnum(text[0]):
                merged.append(" ")
        merged.append(text)
    return "".join(merged)

def merge_consecutive_segments(segments: list[dict], merge_threshold: float = 2.0) -> list[dict]:
    """合并连续的同一说话人短句段落（间隔小于阈值的段落会被合并）。"""
    if not segments:
        return []

    merged: list[dict] = []
    current = {
        "speaker_id": segments[0].get("speaker_id", "UNKNOWN"),
        "texts": [segments[0].get("text", "")],
        "start": float(segments[0].get("start", 0.0)),
        "end": float(segments[0].get("end", 0.0)),
    }

    for seg in segments[1:]:
        speaker_id = seg.get("speaker_id", "UNKNOWN")
        start = float(seg.get("start", 0.0))
        end = float(seg.get("end", 0.0))
        gap = start - float(current["end"])
        if speaker_id == current["speaker_id"] and gap < float(merge_threshold):
            current["texts"].append(seg.get("text", ""))
            current["end"] = end
            continue

        merged.append(
            {
                "speaker_id": current["speaker_id"],
                "text": smart_join_texts(current["texts"]),
                "start": float(current["start"]),
                "end": float(current["end"]),
                "duration": float(current["end"]) - float(current["start"]),
            }
        )
        current = {"speaker_id": speaker_id, "texts": [seg.get("text", "")], "start": start, "end": end}

    merged.append(
        {
            "speaker_id": current["speaker_id"],
            "text": smart_join_texts(current["texts"]),
            "start": float(current["start"]),
            "end": float(current["end"]),
            "duration": float(current["end"]) - float(current["start"]),
        }
    )
    return merged

def generate_markdown(segments: list[dict], title: str) -> str:
    """生成与 audio-transcriber 接近的 Markdown 对话记录（含说话人统计）。"""
    lines: list[str] = []
    lines.append(f"# {title}\n")
    lines.append("> 生成时间：自动转写\n")
    lines.append(f"> 总时长：{format_timestamp(segments[-1]['end'] if segments else 0)}\n")

    speakers: dict[str, dict[str, float]] = {}
    for seg in segments:
        spk = str(seg.get("speaker_id", "UNKNOWN"))
        if spk not in speakers:
            speakers[spk] = {"count": 0.0, "duration": 0.0}
        speakers[spk]["count"] += 1.0
        speakers[spk]["duration"] += float(seg.get("duration", 0.0))

    lines.append("\n## 📊 说话人统计\n")
    lines.append("| 说话人 | 发言次数 | 总时长 |")
    lines.append("|--------|---------|--------|")
    for spk, stats in sorted(speakers.items(), key=lambda x: x[0]):
        lines.append(f"| {spk} | {int(stats['count'])} | {format_timestamp(stats['duration'])} |")

    lines.append("\n---\n")
    lines.append("## 📝 对话记录\n")

    current_speaker = None
    for seg in segments:
        timestamp = format_timestamp(float(seg.get("start", 0.0)))
        speaker = str(seg.get("speaker_id", "UNKNOWN"))
        text = str(seg.get("text", "")).strip()
        if speaker != current_speaker:
            lines.append(f"\n### 【{speaker}】\n")
            current_speaker = speaker
        lines.append(f"**[{timestamp}]** {text}\n")

    return "\n".join(lines)

def build_asr_options(args) -> dict:
    """根据命令行参数构造 Faster-Whisper 的 asr_options。"""
    options: dict = {
        "initial_prompt": args.prompt,
        "beam_size": args.beam_size,
        "best_of": args.best_of,
        "patience": args.patience,
        "length_penalty": args.length_penalty,
        "repetition_penalty": args.repetition_penalty,
        "no_repeat_ngram_size": args.no_repeat_ngram_size,
        "temperatures": args.temperatures,
        "no_speech_threshold": args.no_speech_threshold,
        "log_prob_threshold": args.log_prob_threshold,
        "compression_ratio_threshold": args.compression_ratio_threshold,
        "condition_on_previous_text": args.condition_on_previous_text,
        "hallucination_silence_threshold": args.hallucination_silence_threshold,
    }
    if args.hotwords:
        normalized = normalize_hotwords(args.hotwords)
        if normalized:
            options["hotwords"] = normalized
    return options

def build_vad_options(args) -> dict:
    """根据命令行参数构造 WhisperX 的 vad_options。"""
    return {
        "chunk_size": args.chunk_size,
        "vad_onset": args.vad_onset,
        "vad_offset": args.vad_offset,
    }

def transcribe_audio(args):
    """使用 WhisperX 对单个音频进行转写，并输出 Markdown（含 JSON 结构化结果）。"""
    try:
        import torch
        import whisperx
        from whisperx.vads.vad import Vad
    except ModuleNotFoundError as e:
        raise ModuleNotFoundError("缺少依赖：请先安装 torch 与 whisperx 再运行转写。") from e

    class SegmentX:
        """轻量级语音段对象（兼容 WhisperX VAD 所需的 start/end/speaker 属性）。"""

        def __init__(self, start: float, end: float, speaker: Optional[str] = None):
            """创建一个语音段。"""
            self.start = start
            self.end = end
            self.speaker = speaker

    class FixedChunkVad(Vad):
        """将音频按固定窗口切分为连续语音段，避免外部 VAD 依赖与网络下载。"""

        def __init__(self, chunk_size: float = 30.0, vad_onset: float = 0.5):
            """初始化固定切块 VAD。"""
            super().__init__(vad_onset)
            self.chunk_size = float(chunk_size)

        def __call__(self, audio, **kwargs):
            """把整段音频按 chunk_size 连续切分为多个语音段。"""
            waveform = audio["waveform"]
            sample_rate = audio["sample_rate"]
            duration = float(len(waveform)) / float(sample_rate)

            segments = []
            start = 0.0
            while start < duration:
                end = min(start + self.chunk_size, duration)
                if end > start:
                    segments.append(SegmentX(start, end, "UNKNOWN"))
                start = end
            return segments

        @staticmethod
        def preprocess_audio(audio):
            """保持 whisperx 默认数据格式，不做额外预处理。"""
            return audio

        @staticmethod
        def merge_chunks(
            segments_list,
            chunk_size,
            onset: float = 0.5,
            offset: Optional[float] = None,
        ):
            """将 Segment 列表转换为 FasterWhisperPipeline 所需的 dict 列表。"""
            merged_segments = []
            for seg in segments_list:
                start = float(seg.start)
                end = float(seg.end)
                merged_segments.append({"start": start, "end": end, "segments": [(start, end)]})
            return merged_segments

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"--- WhisperX Runner on {device} ---")

    # 1. Transcribe
    print("[1/4] Loading Whisper Model (Int8)...")
    def allowlist_omegaconf_for_torch_load():
        """放宽 torch.load 的安全反序列化限制，用于兼容 pyannote/omegaconf 对象。"""
        try:
            add_safe_globals = getattr(getattr(torch, "serialization", None), "add_safe_globals", None)
            if add_safe_globals is None:
                return
            from omegaconf.base import ContainerMetadata
            from omegaconf.listconfig import ListConfig
            from omegaconf.dictconfig import DictConfig
            try:
                from torch.torch_version import TorchVersion
                from pyannote.audio.core.task import Specifications, Problem, Resolution
                safe_globals = [ContainerMetadata, ListConfig, DictConfig, TorchVersion, Specifications, Problem, Resolution]
            except ImportError:
                safe_globals = [ContainerMetadata, ListConfig, DictConfig]
            
            add_safe_globals(safe_globals)
        except Exception:
            return

    def load_asr_with_fallbacks():
        """按 compute_type 与 VAD 组合尝试加载 ASR，失败时自动回退。"""
        compute_types = [COMPUTE_TYPE] if COMPUTE_TYPE else []
        if "float16" not in compute_types:
            compute_types.append("float16")

        asr_options = build_asr_options(args)
        vad_options = build_vad_options(args)

        vad_attempts = []
        if args.vad == "auto":
            vad_attempts = ["silero", "fixed"]
        else:
            vad_attempts = [args.vad]

        last_error = None
        for ct in compute_types:
            for vad in vad_attempts:
                try:
                    if vad == "pyannote":
                        allowlist_omegaconf_for_torch_load()
                        return whisperx.load_model(
                            args.model_size,
                            device,
                            compute_type=ct,
                            language=args.language,
                            vad_method="pyannote",
                            vad_options=vad_options,
                            asr_options=asr_options,
                        )
                    if vad == "silero":
                        return whisperx.load_model(
                            args.model_size,
                            device,
                            compute_type=ct,
                            language=args.language,
                            vad_method="silero",
                            vad_options=vad_options,
                            asr_options=asr_options,
                        )
                    if vad == "fixed":
                        return whisperx.load_model(
                            args.model_size,
                            device,
                            compute_type=ct,
                            language=args.language,
                            vad_model=FixedChunkVad(chunk_size=args.chunk_size),
                            vad_options=vad_options,
                            asr_options=asr_options,
                        )
                except Exception as e:
                    last_error = e
                    print(f"ASR load failed (compute={ct}, vad={vad}): {e}")
                    continue

        raise last_error if last_error is not None else RuntimeError("ASR load failed")

    model = load_asr_with_fallbacks()

    audio = whisperx.load_audio(args.file)
    result = model.transcribe(audio, batch_size=args.batch_size, language=args.language, chunk_size=args.chunk_size)
    del model; clear_gpu_memory()

    # 2. Align
    if not args.no_align:
        print("[2/4] Aligning...")
        try:
            align_device = device
            model_a, metadata = whisperx.load_align_model(language_code=args.language, device=align_device)
            result = whisperx.align(result["segments"], model_a, metadata, audio, align_device, return_char_alignments=False)
            del model_a; clear_gpu_memory()
        except Exception as e:
            print(f"Alignment failed: {e}")
    else:
        print("[2/4] Alignment skipped (--no-align)")

    # 3. Diarize
    if not args.no_diarization:
        print("[3/4] Diarizing...")
        try:
            if not HF_TOKEN:
                raise RuntimeError("环境变量 HF_TOKEN 未设置，无法启用说话人分离（pyannote 模型需要鉴权）。")
            allowlist_omegaconf_for_torch_load()
            from whisperx.diarize import DiarizationPipeline
            diarize_model = DiarizationPipeline(use_auth_token=HF_TOKEN, device=device)
            diarize_segments = diarize_model(
                audio,
                num_speakers=args.num_speakers,
                min_speakers=args.min_speakers,
                max_speakers=args.max_speakers,
            )
            result = whisperx.assign_word_speakers(diarize_segments, result)
            del diarize_model; clear_gpu_memory()
        except Exception as e:
            print(f"Diarization failed: {e}")
    else:
        print("[3/4] Diarization skipped (--no-diarization)")

    # 4. Output
    print("[4/4] Saving Results...")
    os.makedirs(args.output, exist_ok=True)

    base_name = Path(args.file).stem
    title = args.title or base_name
    md_path = os.path.join(args.output, f"{base_name}_对话记录.md")
    json_path = os.path.join(args.output, f"{base_name}_transcript.json")

    raw_segments: list[dict] = []
    for seg in result.get("segments", []):
        raw_segments.append(
            {
                "speaker_id": seg.get("speaker", "UNKNOWN"),
                "text": seg.get("text", ""),
                "start": float(seg.get("start", 0.0)),
                "end": float(seg.get("end", 0.0)),
            }
        )

    merged_segments = merge_consecutive_segments(raw_segments, merge_threshold=float(args.merge_threshold))
    md_content = generate_markdown(merged_segments, title=title)
    payload = {"segments": merged_segments}

    md_with_json = (
        md_content
        + "\n\n---\n"
        + "## 🧾 JSON 数据（供大模型读取）\n"
        + "```json\n"
        + json.dumps(payload, ensure_ascii=False, indent=2)
        + "\n```\n"
    )

    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_with_json)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    print(f"Done! Markdown saved to {md_path}")
    print(f"Done! JSON saved to {json_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", required=True)
    parser.add_argument("--output", default="output")
    parser.add_argument("--title", default=None)
    parser.add_argument("--prompt", default="BTA, 差旅, 报销, SAP, 费控。")
    parser.add_argument("--prompt-file", default=None)
    parser.add_argument("--hotwords", default=None)
    parser.add_argument("--hotwords-file", default=None)
    parser.add_argument("--beam-size", type=int, default=5)
    parser.add_argument("--best-of", type=int, default=5)
    parser.add_argument("--patience", type=float, default=1.0)
    parser.add_argument("--length-penalty", type=float, default=1.0)
    parser.add_argument("--repetition-penalty", type=float, default=1.0)
    parser.add_argument("--no-repeat-ngram-size", type=int, default=0)
    parser.add_argument("--temperatures", type=parse_temperatures, default=parse_temperatures("0,0.2,0.4,0.6,0.8,1.0"))
    parser.add_argument("--no-speech-threshold", type=float, default=0.6)
    parser.add_argument("--log-prob-threshold", type=float, default=-1.0)
    parser.add_argument("--compression-ratio-threshold", type=float, default=2.4)
    parser.add_argument("--condition-on-previous-text", action="store_true", default=False)
    parser.add_argument("--hallucination-silence-threshold", type=float, default=None)
    parser.add_argument("--no-diarization", action="store_true")
    parser.add_argument("--no-align", action="store_true")
    parser.add_argument("--vad", choices=["auto", "pyannote", "silero", "fixed"], default="auto")
    parser.add_argument("--model-size", default=MODEL_SIZE)
    parser.add_argument("--language", default=LANGUAGE)
    parser.add_argument("--compute-type", default=COMPUTE_TYPE)
    parser.add_argument("--batch-size", type=int, default=BATCH_SIZE)
    parser.add_argument("--chunk-size", type=float, default=10.0)
    parser.add_argument("--vad-onset", type=float, default=0.550)
    parser.add_argument("--vad-offset", type=float, default=0.350)
    parser.add_argument("--num-speakers", type=int, default=None)
    parser.add_argument("--min-speakers", type=int, default=None)
    parser.add_argument("--max-speakers", type=int, default=None)
    parser.add_argument("--merge-threshold", type=float, default=2.0)
    args = parser.parse_args()

    if args.prompt_file:
        args.prompt = load_text_file(args.prompt_file)
    if args.hotwords_file:
        args.hotwords = load_text_file(args.hotwords_file)

    MODEL_SIZE = args.model_size
    LANGUAGE = args.language
    COMPUTE_TYPE = args.compute_type
    BATCH_SIZE = args.batch_size
    transcribe_audio(args)
