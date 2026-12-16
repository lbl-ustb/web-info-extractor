# web-info-extractor

[![CI](https://github.com/lbl-ustb/web-info-extractor/actions/workflows/ci.yml/badge.svg)](https://github.com/lbl-ustb/web-info-extractor/actions/workflows/ci.yml)

一个简单的 Python 网页信息提取命令行工具：输入网页 URL，输出页面标题、有效的 HTTP/HTTPS 超链接绝对地址列表，以及去重后的链接数量。

本项目是 OSSDT-26 课程 Assignment 3 / Assignment 4 的独立练习仓库。

## 功能

- 使用 `requests` 设置超时获取网页，并把超时、连接错误和 HTTP 错误转换为清晰的 `FetchError`。
- 使用 `beautifulsoup4` 解析 HTML，提取 `<title>` 文本；缺少标题时返回空字符串。
- 将相对链接转换为绝对 URL，只保留 HTTP/HTTPS 链接，过滤 `mailto:`、`javascript:`、空链接等无效值。
- 按首次出现顺序去重，返回去重后的链接数量。
- 无有效链接的页面正常返回 `Links: 0`。

## 环境要求与安装

需要 Python 3.13 或更高版本，以及 [uv](https://docs.astral.sh/uv/)。

```bash
git clone https://github.com/lbl-ustb/web-info-extractor.git
cd web-info-extractor
uv sync --locked --all-extras --dev
```

## 运行

```bash
uv run web-info-extractor --timeout 10 https://example.com/
```

`https://example.com/` 当前输出：

```text
Title: Example Domain
Links: 0
```

对于包含有效链接的页面，输出格式为：

```text
Title: Example Page
Links: 2
- https://example.com/docs
- https://example.com/about
```

也可以使用 `uv run python -m web_info_extractor https://example.com/`；`--timeout` 设置请求超时秒数。请求失败时错误写入 stderr，退出码为 `1`。

## 开发、测试与质量检查

自动化测试完全离线，使用 Fake Session 模拟 `requests`，不会访问真实网站。

```bash
uv run pytest --cov=web_info_extractor --cov-branch --cov-report=term-missing
uv run ruff check .
uv run ruff format --check .
uv run pre-commit run --all-files
```

当前结果：20 个测试通过，语句覆盖率 100%（82/82），分支覆盖率 100%（12/12），Ruff 与 pre-commit 全部通过。

## 构建 Python 软件包

项目使用 `uv_build` 构建，`pyproject.toml` 通过 PEP 639 声明 MIT 许可证。

```bash
uv build
```

生成：

```text
dist/web_info_extractor-0.1.0-py3-none-any.whl
dist/web_info_extractor-0.1.0.tar.gz
```

在项目之外的独立虚拟环境中安装 wheel：

```bash
uv venv /tmp/web-info-verify
uv pip install --python /tmp/web-info-verify/bin/python dist/web_info_extractor-0.1.0-py3-none-any.whl
/tmp/web-info-verify/bin/python -c "from web_info_extractor import parse_html; print(parse_html('<title>Demo</title><a href=\"/docs\">Docs</a>', 'https://example.com/'))"
```

## Docker 容器

镜像内使用 uv 按 `uv.lock` 安装运行时与开发依赖，复制了 `src` 和 `tests`，默认启动命令执行全部离线测试：

```bash
docker build -t web-info-extractor:0.1.0 .
docker images web-info-extractor
docker run --rm web-info-extractor:0.1.0
```

容器输出：

```text
....................                                                     [100%]
20 passed in 0.11s
```

pytest 在测试失败时会返回非零退出码，因此 `docker run` 也会失败。

## 持续集成

[`.github/workflows/ci.yml`](.github/workflows/ci.yml) 在任意分支 push、向 `main` 提交 pull request 或手动触发时运行：

- `Test, lint, and package`：按锁文件恢复依赖，运行 Ruff Lint、Ruff Format 检查、带分支覆盖率的 pytest、`uv build`，并上传 `python-packages` Artifact（wheel 与 sdist）。
- `Build and verify Docker image`：执行 `docker build`，再运行容器验证默认 pytest 成功。

## 项目结构

```text
src/web_info_extractor/
├── __init__.py    # 对外导出公共 API
├── __main__.py    # python -m 入口
├── parser.py      # 纯 HTML 解析与链接处理
├── extractor.py   # requests 获取、FetchError 与提取流程
└── cli.py         # 命令行入口与输出格式
tests/             # 解析器、提取器和 CLI 的离线测试
Dockerfile         # 容器化测试环境
.dockerignore
.github/workflows/ci.yml
AGENTS.md          # 项目级 Agent 指令
```

## 许可证

本项目使用 [MIT License](LICENSE)。
