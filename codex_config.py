# -*- coding: utf-8 -*-
"""Codex config.toml 读写工具。

只修改需要改动的键，其余内容（注释、其它配置段）由 tomlkit 原样保留。
每次写入前都会在 backups/ 目录生成一份带时间戳的备份。
"""
from __future__ import annotations

import datetime
import os

import tomlkit
from tomlkit import dumps, parse

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
BACKUP_DIR = os.path.join(PROJECT_DIR, "backups")

# 这些键由本程序管理，写入时会先清空再按当前表单重新赋值；
# 其它未知键（未来 Codex 新增字段）会原样保留。
KNOWN_PROVIDER_KEYS = {
    "name",
    "base_url",
    "wire_api",
    "env_key",
    "requires_openai_auth",
    "experimental_bearer_token",
    "query_params",
    "http_headers",
}

WIRE_APIS = ("responses", "chat", "completions")
AUTH_MODES = ("token", "env", "none")


def find_candidate_paths() -> list[str]:
    """找出本机可能存在的 Codex config.toml（去重后返回）。"""
    candidates = []
    env_home = os.environ.get("CODEX_HOME")
    if env_home:
        candidates.append(os.path.join(env_home, "config.toml"))
    candidates.append(os.path.join(os.path.expanduser("~"), ".codex", "config.toml"))
    # 用户机器的迁移目录（该目录是 C:\Users\17877\.codex 联接的目标）
    alt = r"F:\Codex迁移\.codex\config.toml"
    if os.path.exists(alt):
        candidates.append(alt)

    seen, result = set(), []
    for cand in candidates:
        if os.path.exists(cand):
            real = os.path.realpath(cand)
            if real in seen:
                continue
            seen.add(real)
            result.append(cand)
    return result


def load_document(path: str):
    """读取 config.toml 并返回 tomlkit 文档对象。"""
    with open(path, "r", encoding="utf-8") as f:
        return parse(f.read())


def get_active(doc):
    """返回当前生效的 model_provider / model / review_model。"""
    return {
        "model_provider": str(doc.get("model_provider", "") or ""),
        "model": str(doc.get("model", "") or ""),
        "review_model": str(doc.get("review_model", "") or ""),
    }


def provider_from_toml(pid: str, tbl) -> dict:
    """把 [model_providers.xxx] 表格转成程序内部使用的 dict。"""
    token = tbl.get("experimental_bearer_token")
    env_key = tbl.get("env_key")
    token = str(token) if token else ""
    env_key = str(env_key) if env_key else ""
    if token:
        auth_mode = "token"
    elif env_key:
        auth_mode = "env"
    else:
        auth_mode = "none"
    qp_raw = tbl.get("query_params", {}) or {}
    try:
        query_params = dict(qp_raw)
    except (TypeError, ValueError):
        query_params = {}
    headers_raw = tbl.get("http_headers", []) or []
    try:
        http_headers = list(headers_raw)
    except TypeError:
        http_headers = []
    return {
        "id": pid,
        "name": str(tbl.get("name", pid) or pid),
        "base_url": str(tbl.get("base_url", "") or ""),
        "wire_api": str(tbl.get("wire_api", "chat") or "chat"),
        "auth_mode": auth_mode,
        "token": token,
        "env_key": env_key,
        "requires_openai_auth": bool(tbl.get("requires_openai_auth", False)),
        "query_params": query_params,
        "http_headers": http_headers,
    }


def list_providers(doc) -> list[dict]:
    mp = doc.get("model_providers")
    if mp is None:
        return []
    return [provider_from_toml(str(k), v) for k, v in mp.items()]


def _provider_to_toml(p: dict) -> dict:
    """把内部 provider dict 转为要写入 TOML 的普通 dict。"""
    out: dict = {}
    out["name"] = p.get("name") or p["id"]
    if p.get("base_url"):
        out["base_url"] = p["base_url"]
    if p.get("wire_api") in WIRE_APIS:
        out["wire_api"] = p["wire_api"]
    mode = p.get("auth_mode", "token")
    if mode == "env" and p.get("env_key"):
        out["env_key"] = p["env_key"]
    elif mode == "token" and p.get("token"):
        out["experimental_bearer_token"] = p["token"]
    if p.get("requires_openai_auth"):
        out["requires_openai_auth"] = True
    if p.get("query_params"):
        out["query_params"] = p["query_params"]
    if p.get("http_headers"):
        out["http_headers"] = list(p["http_headers"])
    return out


def _backup(path: str) -> str | None:
    """写入前备份；返回备份文件路径（内容未变化时返回 None）。"""
    os.makedirs(BACKUP_DIR, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    target = os.path.join(BACKUP_DIR, f"config-{stamp}.toml")
    try:
        with open(path, "rb") as src, open(target, "wb") as dst:
            dst.write(src.read())
    except OSError:
        return None
    # 只保留最近 40 份
    backups = sorted(
        (os.path.join(BACKUP_DIR, f) for f in os.listdir(BACKUP_DIR)
         if f.startswith("config-") and f.endswith(".toml")),
        key=os.path.getmtime,
        reverse=True,
    )
    for old in backups[40:]:
        try:
            os.remove(old)
        except OSError:
            pass
    return target


def save_document(path: str, doc) -> bool:
    """备份并原子写入文档；内容没变化时不动文件。返回是否真正写盘。"""
    new_text = dumps(doc)
    try:
        with open(path, "r", encoding="utf-8") as f:
            old_text = f.read()
    except OSError:
        old_text = None
    if old_text == new_text:
        return False
    _backup(path)
    tmp = path + ".switch-tmp.toml"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(new_text)
    os.replace(tmp, path)
    # 写回后立即验证可解析
    with open(path, "r", encoding="utf-8") as f:
        parse(f.read())
    return True


def upsert_provider(path: str, p: dict) -> bool:
    """新增或更新一个 [model_providers.X] 配置块。"""
    doc = load_document(path)
    if "model_providers" not in doc:
        doc["model_providers"] = {}
    mp = doc["model_providers"]
    pid = p["id"]
    values = _provider_to_toml(p)
    if pid not in mp:
        # 一次性赋值完整内容（对 tomlkit 的 OutOfOrderTableProxy 才可靠）
        mp[pid] = values
    else:
        tbl = mp[pid]
        for key in KNOWN_PROVIDER_KEYS:
            if key in tbl:
                del tbl[key]
        for key, value in values.items():
            tbl[key] = value
    return save_document(path, doc)


def remove_provider(path: str, pid: str) -> bool:
    """删除一个 [model_providers.X] 配置块。"""
    doc = load_document(path)
    mp = doc.get("model_providers")
    if mp is None or pid not in mp:
        return False
    del mp[pid]
    return save_document(path, doc)


def set_active(
    path: str,
    provider_id: str,
    model_id: str,
    review_qualified: str | None = None,
    sync_avatar: bool = False,
) -> bool:
    """切换 Codex 当前使用的 provider / model，并可选同步审查模型与桌面头像。"""
    doc = load_document(path)
    doc["model_provider"] = provider_id
    doc["model"] = model_id
    if review_qualified is not None:
        doc["review_model"] = review_qualified
    if sync_avatar:
        if "desktop" not in doc:
            doc["desktop"] = {}
        doc["desktop"]["selected-avatar-id"] = f"custom:{provider_id}"
    return save_document(path, doc)


def model_catalog_path() -> str:
    """Codex models.json 的位置（若存在）。"""
    for base in (
        os.environ.get("CODEX_HOME"),
        os.path.join(os.path.expanduser("~"), ".codex"),
        r"F:\Codex迁移\.codex",
    ):
        if base:
            p = os.path.join(base, "models.json")
            if os.path.exists(p):
                return p
    return ""


def import_models_from_codex_catalog(provider_id: str) -> list[dict]:
    """从 models.json 导入 slug 以 <provider_id>- 开头的模型。"""
    path = model_catalog_path()
    if not path:
        return []
    try:
        import json

        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        models = data.get("models", []) if isinstance(data, dict) else data
    except (OSError, ValueError):
        return []
    prefix = provider_id.lower() + "-"
    result = []
    for m in models:
        slug = str(m.get("slug", ""))
        if slug.lower().startswith(prefix):
            result.append(
                {
                    "id": slug,
                    "name": str(m.get("display_name") or slug),
                    "brand": provider_id.lower(),
                    "desc": str(m.get("description", "") or ""),
                }
            )
    return result
