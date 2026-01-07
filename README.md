# Bash Agent

一个基于 LLM 的终端命令 Agent，可以通过自然语言执行 shell 命令。

## 安装

确保已安装 [uv](https://github.com/astral-sh/uv)，然后运行：

```bash
uv sync
```

## 运行

```bash
uv run python main.py
```

## 使用示例

```
==================================================
🖥️  Terminal Command Agent
==================================================
Type your request and press Enter.
Type 'quit' or 'exit' to stop.

>>> 列出当前目录的文件

👤 User: 列出当前目录的文件

🤖 Assistant: 我将使用 ls 命令来列出当前目录下的所有文件和文件夹。

🔧 Executing: ls
📋 Output:
README.md
main.py
pyproject.toml
uv.lock

🤖 Assistant: 当前目录下包含以下文件和文件夹：
- README.md
- main.py
- pyproject.toml
- uv.lock
```

## 功能

- 接收自然语言请求
- 调用 LLM 分析并决定执行的命令
- 执行 shell 命令并返回结果
- 支持多轮对话和连续命令执行

## 技术栈

- Python 3.12+
- httpx (HTTP 客户端)
- GitHub Models API (GPT-4.1)
