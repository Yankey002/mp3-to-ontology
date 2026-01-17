import os

def split_transcript():
    source_file = r"d:\Projects\app\语音转实体应用\transcripts_spk\财务专访-李燕楠-260113s_对话记录.md"
    output_dir = r"d:\Projects\app\语音转实体应用\transcripts_spk"
    
    # Read source file
    with open(source_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        
    # Header range (Speaker stats etc.) - Lines 1 to 22 (0-indexed: 0 to 22)
    # The user said Lines 1-22 in the viewer (1-indexed). So 0 to 22 in python slice?
    # Let's double check. Viewer said:
    # 20: ---
    # 21: 
    # 22: ## 📝 对话记录
    # So the header we want to prepend is roughly up to line 21 or 22. 
    # Let's take the first 22 lines as the header to include speaker stats.
    # Actually, let's grab everything before "## 📝 对话记录" and the "## 📝 对话记录" itself?
    # Or just the stats. The stats end at line 18, line 20 is separator.
    # Let's include lines 0 to 21 (first 22 lines) as common header.
    header_lines = lines[:22] 
    
    # Segment definitions (1-based lines from plan, converted to 0-based index)
    # Plan:
    # 01 Intro & BTA: 1 - 375
    # 02 CAA: 376 - 1069
    # 03 ECT & ECA: 1070 - 2041
    # 04 OEP: 2042 - 3122
    # 05 General: 3123 - 4465
    
    segments = [
        ("财务专访-李燕楠-260113s_Part1_BTA.md", 0, 375),
        ("财务专访-李燕楠-260113s_Part2_CAA.md", 375, 1069),
        ("财务专访-李燕楠-260113s_Part3_ECT_ECA.md", 1069, 2041),
        ("财务专访-李燕楠-260113s_Part4_OEP.md", 2041, 3122),
        ("财务专访-李燕楠-260113s_Part5_General.md", 3122, 4465)
    ]
    
    print(f"Splitting {source_file} into {len(segments)} parts...")
    
    for filename, start, end in segments:
        output_path = os.path.join(output_dir, filename)
        
        # Determine content lines
        # Determine if we need to adjust start for Part 1? 
        # Part 1 starts at 0. But if we prepend header (which is lines 0-22), we duplicate?
        # No, for Part 1, the range 0-375 ALREADY includes the header.
        # For other parts, we must prepend the header.
        
        if start == 0:
            segment_content = lines[start:end]
        else:
            segment_content = header_lines + ["\n\n## (Continued Segment)\n\n"] + lines[start:end]
            
        with open(output_path, 'w', encoding='utf-8') as out:
            out.writelines(segment_content)
            
        print(f"Created {filename}: {len(segment_content)} lines.")

if __name__ == "__main__":
    split_transcript()
