这是一个非常务实的选择。在中国企业环境（尤其是涉及财务、ERP、BTA 这种专业术语满天飞的场景），**FunASR 的中文识别率通常是“降维打击”级别的**。

既然你选择走这条路，我帮你把“路障”清理一下。这是目前最快跑通 **FunASR (ASR + 说话人分离)** 并输出**结构化数据**的 Python 方案。

### 1. 环境准备 (Python)

你需要安装阿里 ModelScope 社区的库和 FunASR 核心库：

```bash
pip install modelscope funasr
# 如果需要 GPU 加速 (强烈推荐)，请确保安装了 torch 和 torchaudio

```

### 2. 核心代码：一键识别 + 结构化清洗

FunASR 最新的版本已经支持将 ASR（语音转文字）、VAD（静音检测）、PUNC（标点）和 SPK（说话人）串联起来。

这是一个为你定制的脚本，**它不仅识别，还特意针对你的“图谱需求”整理了 JSON 格式**，并且加上了“热词”功能（这对你的 ERP/BTA 术语非常关键）：

```python
from funasr import AutoModel
import json

# 1. 加载模型 (首次运行会自动下载模型，约 1-2GB)
# paraformer-zh: 语音识别主力模型
# fsmn-vad: 检测什么时候有人说话
# ct-punc: 加标点
# cam++: 识别是谁在说话 (Speaker Diarization)
print("正在加载模型...")
model = AutoModel(
    model="paraformer-zh",  
    model_revision="v2.0.4",
    vad_model="fsmn-vad", 
    vad_model_revision="v2.0.4",
    punc_model="ct-punc", 
    punc_model_revision="v2.0.4",
    spk_model="cam++", 
    spk_model_revision="v2.0.2",
)

# 2. 定义你的专业术语 (热词)
# 这能极大提高特定词汇的识别率，防止"BTA"被识别成"彼特A"
hotwords = "BTA报销 OEO审计 预算控制 知识图谱 费控系统"

# 3. 执行识别
audio_file = "./interview_audio.wav" # 替换你的音频路径
print(f"开始处理: {audio_file}")

# batch_size_s: 批处理时长，显存大可以调大
res = model.generate(
    input=audio_file, 
    batch_size_s=300, 
    hotword=hotwords,
    key="interview_01" 
)

# 4. 数据清洗与结构化 (这就是所谓的胶水代码)
# FunASR 的原始输出比较杂，我们需要把它清洗成图谱友好的格式
structured_data = []

# res 通常是一个列表，第一项是结果
if res and len(res) > 0:
    raw_text = res[0].get("text", "")
    sentences = res[0].get("sentence_info", []) 
    
    for item in sentences:
        # 提取核心字段
        segment = {
            "speaker_id": str(item.get("spk")), # 说话人 ID (如 0, 1)
            "text": item.get("text"),           # 识别文本
            "start": item.get("start") / 1000,  # 毫秒转秒
            "end": item.get("end") / 1000,      # 毫秒转秒
            "duration": (item.get("end") - item.get("start")) / 1000
        }
        structured_data.append(segment)

# 5. 导出 JSON
output_path = "interview_data_cleaned.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(structured_data, f, ensure_ascii=False, indent=2)

print(f"处理完成！结构化数据已保存至 {output_path}")

```

### 3. 你会得到的输出 (JSON)

运行上述代码后，你会得到一个非常干净的 JSON，完美契合你下一阶段（LLM 提取）的需求：

```json
[
  {
    "speaker_id": "0",
    "text": "目前的BTA报销流程太繁琐了。",
    "start": 2.15,
    "end": 5.40,
    "duration": 3.25
  },
  {
    "speaker_id": "1",
    "text": "确实，财务那边经常卡单，特别是OEO审计的时候。",
    "start": 5.80,
    "end": 10.20,
    "duration": 4.40
  }
]

```

### 💡 给你目前的 FunASR 方案两个“避坑”建议：

1. **热词 (Hotwords) 是神器：**
我在代码里留了 `hotwords` 变量。请务必把你的 ERP 项目术语、部门简称加进去。FunASR 对热词的加权非常有效，能避免后期在图谱里出现一堆莫名其妙的同音错别字。
2. **说话人 ID 只是数字：**
FunASR 输出的是 `0`, `1`, `2`。它不知道 `0` 是“张经理”。
* **笨办法**：听前几秒，手动做一个映射表（0=面试官, 1=财务）。
* **自动化**：如果面试官声音固定，可以提取面试官的声纹特征存下来，每次跑脚本时自动匹配“谁是面试官”。



**接下来的步骤：**
当你拿到这个 JSON 后，我们就进入了**阶段三：信息提取**。你需要把这个 JSON 喂给 LLM，让它把“痛点”抽出来并建立连线。

你可以先拿一段几分钟的录音跑一下这个脚本，看看识别出来的**专业术语**准不准。如果准，我们就稳了；如果不准，我再教你调整参数。



—————————————————————————————————————————————————————————————————————————————————————————————————————————————————



太棒了，直接上干货。

这是一段精心编写的 **Prompt（指令文本）**，你可以直接复制并粘贴给 Google Antigravity 的 IDE AI 助手（或者 Cursor/Windsurf 等编程 Agent）。

这段指令包含了**环境配置、完整代码逻辑（带数据清洗）、Docker 容器化**以及**硬件申请**，旨在让 AI 一步到位完成部署。

---

### 📋 复制以下内容发送给 IDE AI：

```markdown
# Role: Senior ML DevOps Engineer
# Goal: Deploy a production-ready FunASR Audio Intelligence Service on Antigravity.

I need you to scaffold a Python project to deploy Alibaba's FunASR model as a FastAPI microservice. The service must handle audio file uploads, perform ASR + Speaker Diarization, and return structured JSON.

Please generate the following files and configuration structure:

### 1. `requirements.txt`
Include:
- fastapi
- uvicorn
- python-multipart
- torch
- torchaudio
- funasr
- modelscope

### 2. `Dockerfile`
Use a base image with PyTorch and CUDA support (e.g., `pytorch/pytorch:2.1.0-cuda11.8-cudnn8-runtime`).
CRITICAL: You MUST install `ffmpeg` in the system dependencies (apt-get install -y ffmpeg), as FunASR requires it for audio processing.
Expose port 8080.

### 3. `main.py` (The Application Logic)
Create a FastAPI app with a POST endpoint `/transcribe`.
- **Model Loading:** Initialize `AutoModel` globally on startup with these models:
  - model="paraformer-zh" (ASR)
  - vad_model="fsmn-vad" (Voice Activity Detection)
  - punc_model="ct-punc" (Punctuation)
  - spk_model="cam++" (Speaker Diarization)
- **Hotwords:** Define a default hotword string variable containing: "BTA报销 OEO审计 预算控制 知识图谱 费控系统 ERP集成".
- **Processing:** - Save the uploaded file to a temporary path.
  - Run `model.generate()` with `batch_size_s=300`.
- **Response Formatting:**
  - Parse the raw FunASR output.
  - Return a CLEAN JSON list where each item contains:
    - `speaker_id` (String)
    - `text` (String)
    - `start` (Float, seconds)
    - `end` (Float, seconds)
    - `duration` (Float)
- **Error Handling:** Ensure temp files are cleaned up.

### 4. Antigravity / Deployment Config
- Create a deployment config (e.g., `ag-service.yaml` or `deployment.yaml`).
- Request resources: **GPU is required** (Minimum NVIDIA T4 or L4, 16GB VRAM recommended).
- Set Memory: 16Gi.
- Map Container Port 8080 to Service Port 80.

**Action:** Generate all necessary files, install dependencies in the local environment if possible, and provide the command to start the server locally for testing.

```

---

### 🚀 部署后的验证方法

当 AI 告诉你部署完成后，你可以直接用 `curl` 或者 Postman 测试一下接口是否存活：

```bash
# 假设 Antigravity 给你生成的域名是 https://your-service-url.dev
curl -X POST "https://your-service-url.dev/transcribe" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/你的本地路径/interview_test.wav"

```

### ⚠️ 给你的特别提醒

Antigravity 平台如果默认没有分配 GPU 配额，AI 可能会报错。如果遇到这种情况，请手动在 Antigravity 控制台的 **Resources** 页面将 Runtime 切换为 **GPU-Accelerated (L4 或 T4)**。

这个指令发过去，AI 应该能在一分钟内把代码写好并开始构建。需要我帮你写一个简单的 Python 客户端脚本来批量上传你文件夹里的录音吗？