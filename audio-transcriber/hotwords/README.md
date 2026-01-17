# 热词配置目录

存放不同场景的热词配置文件。

## 使用方式

```bash
# 使用特定热词配置
python client.py -f audio.mp3 --hotwords "$(Get-Content hotwords/bta_travel.txt | Where-Object {$_ -notmatch '^#' -and $_.Trim()} | ForEach-Object {$_.Trim()} | Join-String -Separator ' ')"

# 简化版 (手动复制热词)
python client.py -f audio.mp3 --hotwords "BTA报销 ECA报销 OEO审计 ..."
```

## 配置文件列表

| 文件 | 适用场景 |
|------|----------|
| `bta_travel.txt` | 差旅报销、BTA/ECA 相关访谈 |
| `erp_implementation.txt` | ERP 实施项目访谈 |
| `general_meeting.txt` | 通用会议记录 |

## 添加新配置

1. 创建 `xxx.txt` 文件
2. 每行一个热词
3. 用 `#` 开头的行是注释
4. 建议控制在 **15-30 个热词**
