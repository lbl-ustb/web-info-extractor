# AGENTS.md

本文件是本项目的 Agent 指令。开始修改代码前先阅读本文件，并遵守其中的范围、结构和验证要求。

## 项目目标

开发一个简单的 Python 网页信息提取工具 `web-info-extractor`。输入一个网页 URL，输出：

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

## 功能约束

- 使用 `requests` 获取网页，使用 `beautifulsoup4` 解析 HTML，两者都必须参与真实业务流程。
- 把 HTML 解析与 HTTP 请求分离，解析函数应可以不联网直接测试。
- 相对链接使用页面 URL 转为绝对链接，只保留 `http` 和 `https`，忽略空链接和 `mailto:`、`javascript:` 等非 HTTP(S) 链接。
- 按首次出现顺序去重，不改变其余顺序。
- 请求必须设置超时；HTTP 错误、超时等请求失败要转换为清晰的异常或命令错误提示。
- 没有有效链接是正常情况，返回空列表和数量 `0`。

## 开发工具

- Python 3.13，使用 `uv` 管理虚拟环境、运行时依赖、开发依赖和锁文件。
- 运行时依赖固定为 `requests`、`beautifulsoup4`。
- 测试使用 `pytest` 和 `pytest-cov`，代码质量使用 Ruff 与 pre-commit。
- 不把 `.venv`、缓存、密钥或真实网站内容提交到仓库。

## 计划中的代码组织

```text
src/web_info_extractor/
├── __init__.py       # 对外导出主要 API
├── parser.py         # 纯 HTML 解析、链接规范化与去重
├── extractor.py      # 网页获取类与提取流程
└── cli.py            # 命令行入口与输出格式化
tests/                # 离线自动化测试
```

- 公共函数和类使用类型注解，并写清返回值含义。
- 函数保持单一职责，解析函数不执行网络请求。
- 遵循 Ruff 默认格式，单行不超过 88 个字符。
- 核心业务代码保持精简，目标约 100 行且原则上不超过 150 行（不计测试、配置、注释和空行）。

## 对 Coding Agent 的要求

1. 先阅读现有项目结构，再做最小且完整的修改；不要加入未被要求的功能或框架。
2. 新增依赖只使用 uv 命令，并同步更新 `pyproject.toml` 和 `uv.lock`；不要手工编辑锁文件。
3. 测试必须离线运行，通过 Fake、Stub 或 Mock 模拟 `requests`，不得访问真实网站。
4. 不要通过 `# pragma: no cover` 或排除配置掩盖未测试代码。
5. 完成后运行相关测试和质量检查，如实报告失败与未验证事项；不得编造命令输出。
6. 未经明确要求不要推送到远程、创建 PR 或改写已有 Git 历史。
