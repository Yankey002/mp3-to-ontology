# 🎙️ Audio Transcriber - FunASR 语音转写模块

基于阿里 FunASR 的语音转写服务，支持 ASR + 说话人分离。

---

## 📁 文件结构

```
audio-transcriber/
├── server.py              # FunASR 服务端 (FastAPI)
├── client.py              # 批量转写客户端
├── format_transcript.py   # 结果格式化脚本
└── README.md              # 本文档
```

---

## 🚀 快速开始

### 1. 启动转写服务 (需要 GPU)

> **前置条件**：请确保已安装 CUDA 驱动，并激活 `funasr` 环境。

```bash
# 1. 激活环境
conda activate funasr

# 2. 启动服务
cd audio-transcriber
python server.py
# 服务启动后访问: http://localhost:8080/docs
```

**首次启动**会自动下载模型 (~2GB)：
- `paraformer-zh` (ASR)
- `fsmn-vad` (语音活动检测)
- `ct-punc` (标点恢复)
- `cam++` (说话人分离)

### 2. 转写音频文件

> **注意**：运行客户端脚本同样需要激活 `funasr` 环境。

**单文件转写：**
```bash
python client.py --file ./recording.wav --output ./transcripts
```

**批量转写文件夹：**
```bash
python client.py --folder ./recordings --output ./transcripts
```

**指定服务地址：**
```bash
python client.py --url http://gpu-server:8080 --folder ./recordings
```

**自定义热词** (提高专业术语识别率)：
```bash
python client.py --file audio.wav --hotwords "BTA报销 ERP系统 费控流程"
```

### 3. 格式化转写结果

将 JSON 转换为 Markdown/SRT/纯文本：

```bash
python format_transcript.py -i transcript.json
```

**自定义输出：**
```bash
# 指定输出目录和标题
python format_transcript.py -i data.json -o ./output --title "项目会议"

# 只生成 Markdown
python format_transcript.py -i data.json --formats md

# 调整段落合并阈值 (默认 2 秒)
python format_transcript.py -i data.json --merge-threshold 3.0
```

---

## 📤 输出格式

### JSON (原始结果)
```json
{
  "status": "success",
  "segments": [
    {"speaker_id": "speaker_0", "text": "...", "start": 2.15, "end": 5.40}
  ],
  "total_duration": 4350.5,
  "speaker_count": 3
}
```

### Markdown (对话记录)
```markdown
# 访谈记录

## 📊 说话人统计
| 说话人 | 发言次数 | 总时长 |
|--------|---------|--------|
| speaker_0 | 120 | 25:30 |

## 📝 对话记录

### 【speaker_0】
**[00:15]** 今天我们来讨论 BTA 流程...
```

### SRT (字幕)
```srt
1
00:00:02,150 --> 00:00:05,400
[speaker_0] 今天我们来讨论 BTA 流程...
```

---

## ⚙️ 说话人映射

FunASR 输出的说话人 ID 是数字 (`speaker_0`, `speaker_1`)。

**手动映射方法**：

1. 听录音前几秒确认谁是谁
2. 编辑生成的 Markdown，将 `speaker_0` 替换为实际姓名

**批量替换示例**：
```powershell
(Get-Content transcript.md) -replace 'speaker_0', '调研人（周涛）' -replace 'speaker_1', '提单人（朱俊峰）' | Set-Content transcript_named.md
```

---

## 🔧 常见问题

### GPU 内存不足
调小 `server.py` 中的 `batch_size_s` 参数：
```python
result = model.generate(
    input=temp_path,
    batch_size_s=100,  # 从 200 改为 100
    hotword=active_hotwords,
)
```

### 识别率不高
添加更多热词，尤其是专业术语：
```bash
python client.py --file audio.wav --hotwords "BTA报销 OEO审计 知识图谱 费控系统"
```

### 远程服务超时
增加客户端超时时间（修改 `client.py`）：
```python
response = requests.post(endpoint, files=files, timeout=600)  # 10 分钟
```

---

## 📚 相关文档

- [FunASR 部署提示词](../docs/FunASR部署提示词.md)
- [提取本体 v2](../docs/提取本体v2.md)
