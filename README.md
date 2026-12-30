# UI OCR Replay

一个用来复现和检查 OCR 界面决策的 Python 工具。给它一组自制界面截图，它会读取两个选项，判断目标文字是否唯一匹配，并把建议动作、跳过原因和预期结果写入 JSON 报告。

*An offline Python tool that replays OCR-based decisions on synthetic UI screens. Each case reports what the tool saw, what it decided, and whether the result met its expectation.*

![自制测试界面，第一项 Pending，第二项 Ready](samples/screens/ready-swapped.png)

## 快速运行

需要 Python 3.10 或更高版本。在仓库根目录执行：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m ui_ocr_replay samples/cases.json --report output/transcript-report.json
```

默认模式回放人工编写的识别文本，方便验证匹配、跳过与报告逻辑。实际图片 OCR 演示如下：

```powershell
.\.venv\Scripts\python.exe -m pip install -e ".[ocr]"
.\.venv\Scripts\python.exe -m ui_ocr_replay samples/cases.json --mode image --report output/image-report.json
```

macOS/Linux 可把 `.\.venv\Scripts\python.exe` 换成 `./.venv/bin/python`。依赖安装完成后，回放可在本地离线运行。样例无需模拟器、设备或账号。

## 看一条结果

| 样例 | OCR 或回放输入 | 建议结果 |
| --- | --- | --- |
| `ready-swapped` | `Pending`, `Ready` | `matched`，索引 `1`（第二项） |
| `duplicate-label` | `Ready`, `Ready` | `ambiguous`，跳过 |
| `missing-option` | 空白，`Ready` | `unreadable`，跳过 |
| `repeated-frame` | 同一帧再次到达 | `duplicate_frame`，跳过重复处理 |

`passed` 表示输出符合用例预期。对于重复选项，正确跳过也算通过。样例状态、识别到的文本、预期动作和实际动作都可以在报告中检查。

## 测试和实现

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

仓库包含 12 个自制用例和 11 张合成截图。具体接口、指标、复现方式和限制见[技术文档](docs/architecture.md)。

这个项目从一个个人界面自动化需求发展而来，公开实现由 Codex 协助完成。截图是专门为本仓库绘制的测试素材。
