"""
FunASR Client - Batch Audio Transcription
==========================================
A Python client for batch uploading audio files to the FunASR service.

Usage:
    python client.py --folder /path/to/audio/files
    python client.py --file /path/to/single/audio.wav
    python client.py --url https://your-service-url.dev --folder ./recordings
"""

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Generator

import requests

# Supported audio extensions
AUDIO_EXTENSIONS = {".wav", ".mp3", ".m4a", ".flac", ".ogg", ".aac", ".wma"}


def find_audio_files(folder_path: str) -> Generator[Path, None, None]:
    """Recursively find all audio files in a folder."""
    folder = Path(folder_path)
    if not folder.exists():
        print(f"❌ Folder not found: {folder_path}")
        sys.exit(1)
    
    for file_path in folder.rglob("*"):
        if file_path.suffix.lower() in AUDIO_EXTENSIONS:
            yield file_path


def transcribe_file(
    api_url: str,
    file_path: Path,
    hotwords: str | None = None,
) -> dict:
    """
    Send an audio file to the transcription API.
    
    Args:
        api_url: Base URL of the FunASR service
        file_path: Path to the audio file
        hotwords: Optional custom hotwords
    
    Returns:
        JSON response from the API
    """
    endpoint = f"{api_url.rstrip('/')}/transcribe"
    
    with open(file_path, "rb") as f:
        files = {"file": (file_path.name, f)}
        data = {}
        if hotwords:
            data["hotwords"] = hotwords
        
        response = requests.post(
            endpoint,
            files=files,
            data=data if data else None,
            timeout=300,  # 5 minutes timeout for long audio
        )
    
    response.raise_for_status()
    return response.json()


def format_transcript(result: dict) -> str:
    """Format the transcription result for display."""
    output_lines = []
    
    if result.get("status") != "success":
        return f"❌ Error: {result.get('detail', 'Unknown error')}"
    
    segments = result.get("segments", [])
    current_speaker = None
    
    for seg in segments:
        speaker = seg["speaker_id"]
        text = seg["text"]
        start = seg["start"]
        end = seg["end"]
        
        if speaker != current_speaker:
            output_lines.append(f"\n[{speaker}] ({start:.1f}s - {end:.1f}s)")
            current_speaker = speaker
        
        output_lines.append(f"  {text}")
    
    # Add summary
    output_lines.append(f"\n--- Summary ---")
    output_lines.append(f"Total Duration: {result.get('total_duration', 0):.1f}s")
    output_lines.append(f"Speakers: {result.get('speaker_count', 0)}")
    output_lines.append(f"Segments: {len(segments)}")
    
    return "\n".join(output_lines)


def save_result(result: dict, file_path: Path, output_dir: Path) -> Path:
    """Save the transcription result as JSON."""
    output_path = output_dir / f"{file_path.stem}_transcript.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    return output_path


def main():
    parser = argparse.ArgumentParser(
        description="Batch transcription client for FunASR service"
    )
    parser.add_argument(
        "--url",
        default="http://localhost:8080",
        help="FunASR service URL (default: http://localhost:8080)",
    )
    parser.add_argument(
        "--file",
        type=str,
        help="Path to a single audio file",
    )
    parser.add_argument(
        "--folder",
        type=str,
        help="Path to folder containing audio files",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="./transcripts",
        help="Output directory for JSON results (default: ./transcripts)",
    )
    parser.add_argument(
        "--hotwords",
        type=str,
        help="Custom hotwords (space-separated)",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Print detailed transcription output",
    )
    
    args = parser.parse_args()
    
    if not args.file and not args.folder:
        parser.error("Please specify either --file or --folder")
    
    # Create output directory
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Collect files to process
    files_to_process = []
    
    if args.file:
        file_path = Path(args.file)
        if not file_path.exists():
            print(f"❌ File not found: {args.file}")
            sys.exit(1)
        files_to_process.append(file_path)
    
    if args.folder:
        files_to_process.extend(find_audio_files(args.folder))
    
    if not files_to_process:
        print("❌ No audio files found!")
        sys.exit(1)
    
    print(f"🎙️  FunASR Batch Transcription Client")
    print(f"=" * 50)
    print(f"Service URL: {args.url}")
    print(f"Files to process: {len(files_to_process)}")
    print(f"Output directory: {output_dir.absolute()}")
    print(f"=" * 50)
    
    # Process each file
    success_count = 0
    error_count = 0
    
    for i, file_path in enumerate(files_to_process, 1):
        print(f"\n[{i}/{len(files_to_process)}] Processing: {file_path.name}")
        
        try:
            result = transcribe_file(args.url, file_path, args.hotwords)
            
            # Save JSON result
            output_path = save_result(result, file_path, output_dir)
            print(f"  ✅ Saved: {output_path.name}")
            
            # Print formatted output if verbose
            if args.verbose:
                print(format_transcript(result))
            else:
                # Brief summary
                segments = result.get("segments", [])
                duration = result.get("total_duration", 0)
                speakers = result.get("speaker_count", 0)
                print(f"  📊 {len(segments)} segments, {speakers} speakers, {duration:.1f}s")
            
            success_count += 1
            
        except requests.exceptions.RequestException as e:
            print(f"  ❌ Network error: {e}")
            error_count += 1
        except Exception as e:
            print(f"  ❌ Error: {e}")
            error_count += 1
    
    # Final summary
    print(f"\n{'=' * 50}")
    print(f"🏁 Batch processing complete!")
    print(f"   Success: {success_count}/{len(files_to_process)}")
    if error_count > 0:
        print(f"   Errors: {error_count}")
    print(f"   Results saved to: {output_dir.absolute()}")


if __name__ == "__main__":
    main()
