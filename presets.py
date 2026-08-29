# -*- coding: utf-8 -*-
"""主流模型服务预设与品牌 Logo 映射。

预设中的模型 ID 仅作常见参考，实际可用模型以你的 API 服务商为准，
所有条目都可以在界面里直接修改。
"""

# 品牌 key -> (显示名, Logo 文件名)
BRANDS = {
    "openai": ("OpenAI", "openai.png"),
    "anthropic": ("Claude / Anthropic", "anthropic.png"),
    "deepseek": ("DeepSeek", "deepseek.png"),
    "gemini": ("Google Gemini", "gemini.png"),
    "qwen": ("通义千问 Qwen", "qwen.png"),
    "zhipu": ("智谱 GLM", "zhipu.png"),
    "kimi": ("Kimi 月之暗面", "kimi.png"),
    "moonshot": ("Moonshot", "moonshot.png"),
    "doubao": ("豆包 Doubao", "doubao.png"),
    "volcengine": ("火山引擎", "volcengine.png"),
    "grok": ("Grok (xAI)", "grok.png"),
    "xai": ("xAI", "xai.png"),
    "mistral": ("Mistral", "mistral.png"),
    "meta": ("Meta Llama", "meta.png"),
    "minimax": ("MiniMax", "minimax.png"),
    "stepfun": ("阶跃星辰 StepFun", "stepfun.png"),
    "yi": ("零一万物 Yi", "yi.png"),
    "siliconflow": ("硅基流动 SiliconFlow", "siliconflow.png"),
    "baidu": ("百度文心 ERNIE", "baidu.png"),
    "default": ("通用 / 自定义", "default.png"),
}


def brand_display(brand: str) -> str:
    return BRANDS.get(brand, BRANDS["default"])[0]


def brand_logo(brand: str) -> str:
    return BRANDS.get(brand, BRANDS["default"])[1]


def _m(brand: str, model_id: str, name: str = "", desc: str = "") -> dict:
    return {"id": model_id, "name": name or model_id, "brand": brand, "desc": desc}


PRESETS = [
    {
        "id": "deepseek",
        "name": "DeepSeek",
        "brand": "deepseek",
        "base_url": "https://api.deepseek.com/",
        "wire_api": "chat",
        "env_key": "DEEPSEEK_API_KEY",
        "requires_openai_auth": False,
        "models": [
            _m("deepseek", "deepseek-chat", "DeepSeek-V3.2 (Chat)"),
            _m("deepseek", "deepseek-reasoner", "DeepSeek-R1 (Reasoner)"),
            _m("deepseek", "deepseek-v4-flash", "DeepSeek-V4-Flash"),
            _m("deepseek", "deepseek-v4-pro", "DeepSeek-V4-Pro"),
        ],
    },
    {
        "id": "openai",
        "name": "OpenAI",
        "brand": "openai",
        "base_url": "https://api.openai.com/v1",
        "wire_api": "responses",
        "requires_openai_auth": True,
        "models": [
            _m("openai", "gpt-5.5", "GPT-5.5"),
            _m("openai", "gpt-5.2", "GPT-5.2"),
            _m("openai", "gpt-5", "GPT-5"),
            _m("openai", "gpt-4o", "GPT-4o"),
            _m("openai", "o3", "o3"),
        ],
    },
    {
        "id": "claude",
        "name": "Anthropic Claude",
        "brand": "anthropic",
        "base_url": "https://api.anthropic.com/v1/",
        "wire_api": "chat",
        "env_key": "ANTHROPIC_API_KEY",
        "requires_openai_auth": False,
        "models": [
            _m("anthropic", "claude-sonnet-4-5", "Claude Sonnet 4.5"),
            _m("anthropic", "claude-opus-4-1", "Claude Opus 4.1"),
            _m("anthropic", "claude-haiku-4-5", "Claude Haiku 4.5"),
        ],
    },
    {
        "id": "gemini",
        "name": "Google Gemini",
        "brand": "gemini",
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
        "wire_api": "chat",
        "env_key": "GEMINI_API_KEY",
        "requires_openai_auth": False,
        "models": [
            _m("gemini", "gemini-2.5-pro", "Gemini 2.5 Pro"),
            _m("gemini", "gemini-2.5-flash", "Gemini 2.5 Flash"),
            _m("gemini", "gemini-2.5-flash-lite", "Gemini 2.5 Flash-Lite"),
        ],
    },
    {
        "id": "qwen",
        "name": "通义千问 Qwen",
        "brand": "qwen",
        "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "wire_api": "chat",
        "env_key": "DASHSCOPE_API_KEY",
        "requires_openai_auth": False,
        "models": [
            _m("qwen", "qwen-max", "Qwen Max"),
            _m("qwen", "qwen-plus", "Qwen Plus"),
            _m("qwen", "qwen-turbo", "Qwen Turbo"),
            _m("qwen", "qwen3-coder-plus", "Qwen3 Coder Plus"),
            _m("qwen", "qwen3-max", "Qwen3 Max"),
        ],
    },
    {
        "id": "glm",
        "name": "智谱 GLM",
        "brand": "zhipu",
        "base_url": "https://open.bigmodel.cn/api/paas/v4/",
        "wire_api": "chat",
        "env_key": "ZHIPU_API_KEY",
        "requires_openai_auth": False,
        "models": [
            _m("zhipu", "glm-4.6", "GLM-4.6"),
            _m("zhipu", "glm-4.5", "GLM-4.5"),
            _m("zhipu", "glm-4.5-air", "GLM-4.5 Air"),
            _m("zhipu", "glm-4.6-flash", "GLM-4.6 Flash"),
        ],
    },
    {
        "id": "kimi",
        "name": "Kimi (Moonshot)",
        "brand": "kimi",
        "base_url": "https://api.moonshot.cn/v1",
        "wire_api": "chat",
        "env_key": "MOONSHOT_API_KEY",
        "requires_openai_auth": False,
        "models": [
            _m("kimi", "kimi-k2-0711-preview", "Kimi K2 (0711)"),
            _m("kimi", "kimi-k2-turbo-preview", "Kimi K2 Turbo"),
            _m("kimi", "kimi-latest", "Kimi Latest"),
            _m("kimi", "moonshot-v1-128k", "Moonshot v1 128K"),
        ],
    },
    {
        "id": "doubao",
        "name": "豆包 Doubao",
        "brand": "doubao",
        "base_url": "https://ark.cn-beijing.volces.com/api/v3",
        "wire_api": "chat",
        "env_key": "ARK_API_KEY",
        "requires_openai_auth": False,
        "models": [
            _m("doubao", "doubao-seed-1-6", "Doubao Seed 1.6"),
            _m("doubao", "doubao-seed-1-6-flash", "Doubao Seed 1.6 Flash"),
            _m("doubao", "doubao-pro-32k", "Doubao Pro 32K"),
        ],
    },
    {
        "id": "grok",
        "name": "Grok (xAI)",
        "brand": "grok",
        "base_url": "https://api.x.ai/v1",
        "wire_api": "chat",
        "env_key": "XAI_API_KEY",
        "requires_openai_auth": False,
        "models": [
            _m("grok", "grok-4", "Grok 4"),
            _m("grok", "grok-3", "Grok 3"),
            _m("grok", "grok-3-mini", "Grok 3 Mini"),
        ],
    },
    {
        "id": "mistral",
        "name": "Mistral",
        "brand": "mistral",
        "base_url": "https://api.mistral.ai/v1",
        "wire_api": "chat",
        "env_key": "MISTRAL_API_KEY",
        "requires_openai_auth": False,
        "models": [
            _m("mistral", "mistral-large-latest", "Mistral Large"),
            _m("mistral", "mistral-small-latest", "Mistral Small"),
            _m("mistral", "codestral-latest", "Codestral"),
        ],
    },
    {
        "id": "ernie",
        "name": "百度文心 ERNIE",
        "brand": "baidu",
        "base_url": "https://qianfan.baidubce.com/v2",
        "wire_api": "chat",
        "env_key": "QIANFAN_ACCESS_KEY",
        "requires_openai_auth": False,
        "models": [
            _m("baidu", "ernie-4.5-turbo-128k", "ERNIE 4.5 Turbo 128K"),
            _m("baidu", "ernie-4.0-8k", "ERNIE 4.0 8K"),
            _m("baidu", "ernie-speed-128k", "ERNIE Speed 128K"),
        ],
    },
    {
        "id": "minimax",
        "name": "MiniMax",
        "brand": "minimax",
        "base_url": "https://api.minimax.chat/v1",
        "wire_api": "chat",
        "env_key": "MINIMAX_API_KEY",
        "requires_openai_auth": False,
        "models": [
            _m("minimax", "MiniMax-Text-01", "MiniMax Text 01"),
            _m("minimax", "MiniMax-M1", "MiniMax M1"),
            _m("minimax", "abab6.5s-chat", "abab6.5s"),
        ],
    },
    {
        "id": "stepfun",
        "name": "阶跃星辰 StepFun",
        "brand": "stepfun",
        "base_url": "https://api.stepfun.com/v1",
        "wire_api": "chat",
        "env_key": "STEPFUN_API_KEY",
        "requires_openai_auth": False,
        "models": [
            _m("stepfun", "step-2-16k", "Step 2 16K"),
            _m("stepfun", "step-1-8k", "Step 1 8K"),
            _m("stepfun", "step-1-flash", "Step 1 Flash"),
        ],
    },
    {
        "id": "yi",
        "name": "零一万物 Yi",
        "brand": "yi",
        "base_url": "https://api.lingyiwanwu.com/v1",
        "wire_api": "chat",
        "env_key": "YI_API_KEY",
        "requires_openai_auth": False,
        "models": [
            _m("yi", "yi-lightning", "Yi Lightning"),
            _m("yi", "yi-large", "Yi Large"),
            _m("yi", "yi-medium", "Yi Medium"),
        ],
    },
    {
        "id": "siliconflow",
        "name": "硅基流动 SiliconFlow",
        "brand": "siliconflow",
        "base_url": "https://api.siliconflow.cn/v1",
        "wire_api": "chat",
        "env_key": "SILICONFLOW_API_KEY",
        "requires_openai_auth": False,
        "models": [
            _m("siliconflow", "Qwen/Qwen3-Coder-480B-A35B-Instruct", "Qwen3 Coder 480B"),
            _m("siliconflow", "Qwen/Qwen3-235B-A22B-Instruct", "Qwen3 235B"),
            _m("siliconflow", "deepseek-ai/DeepSeek-V3", "DeepSeek V3"),
            _m("siliconflow", "Pro/deepseek-ai/DeepSeek-R1", "DeepSeek R1 (Pro)"),
        ],
    },
]


def preset_by_id(pid: str) -> dict | None:
    for preset in PRESETS:
        if preset["id"] == pid:
            return preset
    return None


def infer_brand(provider_id: str, provider_name: str = "") -> str:
    """根据服务商 ID / 名称猜测品牌，用于显示 Logo。"""
    text = f"{provider_id} {provider_name}".lower()
    rules = [
        ("deepseek", "deepseek"),
        ("openai", "openai"),
        ("gpt", "openai"),
        ("anthropic", "anthropic"),
        ("claude", "anthropic"),
        ("gemini", "gemini"),
        ("google", "gemini"),
        ("qwen", "qwen"),
        ("dashscope", "qwen"),
        ("zhipu", "zhipu"),
        ("bigmodel", "zhipu"),
        ("glm", "zhipu"),
        ("z.ai", "zhipu"),
        ("kimi", "kimi"),
        ("moonshot", "kimi"),
        ("doubao", "doubao"),
        ("volcengine", "doubao"),
        ("ark", "doubao"),
        ("grok", "grok"),
        ("xai", "grok"),
        ("mistral", "mistral"),
        ("llama", "meta"),
        ("meta", "meta"),
        ("minimax", "minimax"),
        ("stepfun", "stepfun"),
        ("step", "stepfun"),
        ("lingyi", "yi"),
        ("yi", "yi"),
        ("yi-", "yi"),
        ("siliconflow", "siliconflow"),
        ("silicon", "siliconflow"),
        ("ernie", "baidu"),
        ("qianfan", "baidu"),
        ("baidu", "baidu"),
    ]
    for key, brand in rules:
        if key in text:
            return brand
    return "default"
