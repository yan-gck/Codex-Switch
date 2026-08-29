# Codex API 切换器

一个本地运行的图形化小工具，用来在 Codex 的多个自定义 API（模型服务商）之间**一键切换**。它直接读写你的 Codex 配置文件 `config.toml`，并自动备份，改坏了也能一键恢复。

## 功能

- 左侧列出 `config.toml` 里已有的全部 `[model_providers.*]` 服务商，显示名称、Base URL、模型数量、当前使用状态；
- 右侧按服务商展示模型清单，显示品牌 Logo、模型 ID、显示名称，点击「切换」即写入配置；
- 支持从内置预设一键创建 DeepSeek / OpenAI / Claude / Gemini / 通义千问 / 智谱 GLM / Kimi / 豆包 / Grok / Mistral / 文心 / MiniMax / 阶跃 / 零一万物 / 硅基流动 等服务商；
- 支持编辑服务商（Base URL、wire_api、令牌、环境变量、高级参数）和增删模型；
- 切换时可选择同时更新「审查模型 (review_model)」和桌面头像；
- 每次写入前自动备份 `config.toml` 到 `backups/` 目录（保留最近 40 份）。

## 使用方法

1. 双击 **启动切换器.bat**（需要 Python 3.10+，Windows 上装了 python.org 的 Python 即可，无需安装任何第三方库）；
2. 左侧选择服务商，右侧选择模型，点击「切换」；
3. **新会话 / 重启 Codex 后生效**。

程序会自动找到 `C:\Users\<你>\\.codex\config.toml`（或 `CODEX_HOME` 指向的位置）。如果检测不到，点右上角「选择配置文件」手动指定。

## 数据与安全

- 服务商定义（名称、地址、令牌、wire_api 等）直接读写 Codex 的 `config.toml`，这是 Codex 本身存储自定义 API 的地方；
- 模型清单存在本目录的 `catalog.json`，不会写入 Codex 配置；
- API 令牌以明文保存在 `config.toml` 的 `experimental_bearer_token` 字段（Codex 官方自定义 Provider 的存储方式），请妥善保管好你的 `.codex` 目录；
- 每个备份文件是完整快照，恢复方法：把 `backups\config-时间戳.toml` 复制回配置目录并改名为 `config.toml`。

## 常见问题

- **切换后没生效？** Codex 在会话启动时读取配置，请开一个新会话或完全退出并重新打开 Codex。
- **模型调用报 404 / 模型不存在？** 模型 ID 必须与你的 API 服务商实际支持的名称一致。预设里的模型只是常见参考，可在「编辑」里改成服务商后台显示的确切 ID。
- **接口类型选哪个？** 官方 OpenAI 兼容服务通常用 `responses` 或 `chat`；中转站一般选 `chat`（即 `/v1/chat/completions`）；少数旧接口用 `completions`。
- **令牌放在哪？** 两种方式：直接填「API 令牌」，会写入 `experimental_bearer_token`；或选「环境变量」并填变量名（如 `DEEPSEEK_API_KEY`），Codex 启动时从环境读取。

## 目录结构

```
app.py              图形界面主程序
codex_config.py     config.toml 读写与备份逻辑
presets.py          主流服务商预设与品牌 Logo 映射
catalog.json        模型清单（自动生成）
settings.json       界面设置（自动生成）
assets/logos/       模型品牌 Logo
backups/            配置备份
vendor/tomlkit/     内嵌的 TOML 解析库（免安装）
```

## Logo 来源

Logo 取自各品牌官方渠道与 [lobehub/lobe-icons](https://github.com/lobehub/lobe-icons)（OpenAI、Anthropic、DeepSeek、Gemini、Qwen、GLM、Kimi、豆包、火山引擎、Grok、Mistral、Meta、MiniMax、阶跃星辰、零一万物、硅基流动、百度等），仅用于本工具界面的本地展示。
