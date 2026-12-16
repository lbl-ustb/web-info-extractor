# web-info-extractor

一个简单的 Python 网页信息提取命令行工具：输入网页 URL，输出页面标题、有效的 HTTP/HTTPS 超链接绝对地址列表，以及去重后的链接数量。

本项目是 OSSDT-26 课程 Assignment 3 / Assignment 4 的独立练习仓库。

## 功能

- 使用 `requests` 设置超时获取网页，并把超时、连接错误和 HTTP 错误转换为清晰的 `FetchError`。
- 使用 `beautifulsoup4` 解析 HTML，提取 `<title>` 文本；缺少标题时返回空字符串。
- 将相对链接转换为绝对 URL，只保留 HTTP/HTTPS 链接，过滤 `mailto:`、`javascript:`、空链接等无效值。
- 按首次出现顺序去重，返回去重后的链接数量。
- 无有效链接的页面正常返回 `Links: 0`。

## 环境与安装

需要 Python 3.13 或更高版本，以及 [uv](https://docs.astral.sh/uv/)。

```bash
git clone https://github.com/lbl-ustb/web-info-extractor.git
cd web-info-extractor
uv sync --locked --all-extras --dev
```

## 运行

```bash
uv run web-info-extractor https://example.com/
```

输出格式：

```text
Title: Example Page
Links: 2
- https://example.com/docs
- https://example.com/about
```

也可以使用 `uv run python -m web_info_extractor https://example.com/`，或通过 `--timeout 5` 设置请求超时秒数。请求失败时错误写入 stderr，退出码为 `1`。

## 开发与测试

测试完全离线，使用 Fake Session 模拟 `requests`，不会访问真实网站。

```bash
uv run pytest --cov=web_info_extractor --cov-branch --cov-report=term-missing
uv run ruff check .
uv run ruff format --check .
uv run pre-commit run --all-files
```

当前测试结果：20 个测试通过，语句覆盖率 100%（82/82 条语句），分支覆盖率 100%（12/12 个分支）。

## 项目结构

```text
src/web_info_extractor/
├── __init__.py    # 对外导出公共 API
├── __main__.py    # python -m 入口
├── parser.py      # 纯 HTML 解析与链接处理
├── extractor.py   # requests 获取、FetchError 与提取流程
└── cli.py         # 命令行入口与输出格式
tests/             # 解析器、提取器和 CLI 的离线测试
AGENTS.md          # 项目级 Agent 指令
```

## 许可证

本项目使用 [MIT License](LICENSE)。
