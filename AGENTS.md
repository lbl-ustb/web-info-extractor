# AGENTS.md

本文件是本项目的 Agent 指令。开始修改代码前先阅读本文件，并遵守其中的范围、结构、测试和质量要求。

## 项目目标

`web-info-extractor` 是一个 Python 命令行网页信息提取工具。输入一个网页 URL，输出：

1. 网页 `<title>` 文本；缺少标题时返回空字符串。
2. 页面中有效的 HTTP/HTTPS 超链接绝对 URL 列表。
3. 按首次出现顺序去重后的超链接数量。

命令行输出格式：

```text
Title: Example Page
Links: 2
- https://example.com/docs
- https://example.com/about
```

## 当前项目结构

```text
src/web_info_extractor/
├── __init__.py       # 对外导出 PageInfo、parse_html、WebInfoExtractor、FetchError、main
├── __main__.py       # 支持 python -m web_info_extractor
├── parser.py         # parse_html：纯 HTML 解析、链接规范化、过滤与去重
├── extractor.py      # WebInfoExtractor、FetchError：requests 获取网页并调用解析器
└── cli.py            # argparse 参数、format_page 输出格式、退出码
tests/
├── test_parser.py    # 标题、相对链接、非 HTTP(S)、重复链接等解析测试
├── test_extractor.py # FakeSession 离线模拟超时、连接错误、HTTP 错误和参数校验
└── test_cli.py       # 输出格式、错误提示、退出码和模块入口测试
```

## 功能与设计约束

- 使用 `requests` 获取网页，使用 `beautifulsoup4` 解析 HTML，两个库都参与真实业务流程。
- `parse_html(html, base_url)` 不执行网络请求，可在离线测试中直接调用。
- `WebInfoExtractor.fetch` 必须设置超时并将请求失败转换为 `FetchError`；`extract` 组合获取与解析。
- 链接用页面 URL 转为绝对地址，只保留具有 `http` 或 `https` 协议且包含主机的链接，按首次出现顺序去重。
- 没有有效链接属于正常情况，返回空列表和数量 `0`。
- 核心业务代码保持精简（语句数约 80，原则上不超过 150 行，不计测试、配置、注释与空行）。

## 开发工具与依赖

- Python 3.13，使用 `uv` 管理虚拟环境、依赖和锁文件 `uv.lock`。
- 运行时依赖：`requests`、`beautifulsoup4`，必须通过 `uv add` 修改。
- 开发依赖：`pytest`、`pytest-cov`、`Ruff`、`pre-commit`，放入 `[dependency-groups].dev`。
- 不提交 `.venv`、`.coverage`、缓存、构建产物、密钥或真实网站内容。

## 测试、覆盖率与质量命令

修改后按顺序运行以下命令，并如实报告结果：

```bash
uv sync --locked --all-extras --dev
uv run pytest --cov=web_info_extractor --cov-branch --cov-report=term-missing
uv run ruff check .
uv run ruff format --check .
uv run pre-commit run --all-files
```

质量门槛：

1. 自动化测试必须完全离线，通过 Fake、Stub、Mock 或依赖注入模拟 HTTP，不能访问真实网站。
2. 自写业务代码语句覆盖率必须保持 **100%**，分支覆盖率必须至少 50%（当前为 100%）。
3. 不得通过 `# pragma: no cover`、排除文件或配置等方式人为抬高覆盖率；未覆盖的分支需说明位置和原因。
4. Ruff 使用 `line-length = 88`，lint 至少选择 `E4`、`E7`、`E9`、`F`。
5. `.pre-commit-config.yaml` 使用 `ruff-check` 和 `ruff-format`；已通过 `uv run pre-commit install` 安装 Git Hook，提交前应正常执行。

## 对 Coding Agent 的要求

1. 先阅读现有模块、测试和 `uv.lock`，再做最小且完整的修改，不添加未被要求的功能或框架。
2. 变更行为时同步添加或更新测试，保持所有断言检查真实结果或预期异常。
3. 只使用 uv 管理依赖；不要手工编辑 `uv.lock`，不要通过关闭检查或删除测试来让命令通过。
4. 完成后运行上述测试、Ruff 和 pre-commit，区分已实际验证的结果与未验证事项，不得编造输出。
5. 保持提交说明准确概括阶段修改；未经明确要求不要改写已有历史或强行推送。
