# -*- coding: utf-8 -*-
"""Codex API 切换器 —— 简洁的图形界面，一键切换 Codex 的自定义 API / 模型。"""
from __future__ import annotations

import json
import os
import re
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))

import codex_config
from presets import PRESETS, brand_display, infer_brand

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
LOGO_DIR = os.path.join(PROJECT_DIR, "assets", "logos")
CATALOG_PATH = os.path.join(PROJECT_DIR, "catalog.json")
SETTINGS_PATH = os.path.join(PROJECT_DIR, "settings.json")

# ---------------- 主题配色 ----------------
BG = "#0e1116"
PANEL = "#141a22"
CARD = "#1b222d"
CARD_HOVER = "#202a37"
CARD_SELECT = "#253041"
BORDER = "#2b3441"
TEXT = "#e6edf3"
MUTED = "#8b98a5"
ACCENT = "#4f8cff"
ACCENT_HOVER = "#6ba1ff"
SUCCESS = "#3fb950"
DANGER = "#f85149"
GOLD = "#d29922"

FONT = ("Microsoft YaHei UI", 10)
FONT_SM = ("Microsoft YaHei UI", 9)
FONT_BOLD = ("Microsoft YaHei UI", 10, "bold")
FONT_TITLE = ("Microsoft YaHei UI", 14, "bold")


def setup_dpi():
    try:
        import ctypes

        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass


# ---------------- 数据文件 ----------------


def load_json(path: str, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def save_json(path: str, data) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)


def load_settings() -> dict:
    return load_json(SETTINGS_PATH, {"config_path": "", "sync_review": False, "sync_avatar": False})


def save_settings(settings: dict) -> None:
    save_json(SETTINGS_PATH, settings)


def load_catalog() -> dict:
    return load_json(CATALOG_PATH, {"models": {}})


def save_catalog(catalog: dict) -> None:
    save_json(CATALOG_PATH, catalog)


# ---------------- 小部件 ----------------


class ScrollFrame(tk.Frame):
    """带滚动条和滚轮支持的容器。"""

    def __init__(self, master, bg=CARD, **kwargs):
        super().__init__(master, bg=bg, **kwargs)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.vbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.vbar.set)
        self.vbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.inner = tk.Frame(self.canvas, bg=bg)
        self._win = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.inner.bind("<Configure>", self._on_inner_config)
        self.canvas.bind("<Configure>", self._on_canvas_config)
        self.canvas.bind("<Enter>", self._bind_wheel)
        self.canvas.bind("<Leave>", self._unbind_wheel)

    def _on_inner_config(self, _event=None):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_config(self, event):
        self.canvas.itemconfigure(self._win, width=event.width)

    def _bind_wheel(self, _event=None):
        self.canvas.bind_all("<MouseWheel>", self._on_wheel)

    def _unbind_wheel(self, _event=None):
        self.canvas.unbind_all("<MouseWheel>")

    def _on_wheel(self, event):
        self.canvas.yview_scroll(int(-event.delta / 120), "units")

    def clear(self):
        for child in self.inner.winfo_children():
            child.destroy()


class Card(tk.Frame):
    """可点击的高亮卡片。"""

    def __init__(self, master, command=None, **kwargs):
        super().__init__(
            master,
            bg=CARD,
            highlightbackground=BORDER,
            highlightcolor=BORDER,
            highlightthickness=1,
            bd=0,
            **kwargs,
        )
        self.command = command
        self.selected = False
        for widget in (self,):
            widget.bind("<Enter>", self._on_enter)
            widget.bind("<Leave>", self._on_leave)
            widget.bind("<Button-1>", self._on_click)

    def _bind_children(self, widget):
        for child in widget.winfo_children():
            child.bind("<Enter>", self._on_enter)
            child.bind("<Leave>", self._on_leave)
            child.bind("<Button-1>", self._on_click)
            self._bind_children(child)

    def _on_enter(self, _event=None):
        if not self.selected:
            self.configure(bg=CARD_HOVER)
            self._set_children_bg(CARD_HOVER)

    def _on_leave(self, _event=None):
        if not self.selected:
            self.configure(bg=CARD)
            self._set_children_bg(CARD)

    def _set_children_bg(self, color):
        def walk(widget):
            for child in widget.winfo_children():
                try:
                    if str(child.cget("bg")) in (CARD, CARD_HOVER):
                        child.configure(bg=color)
                except tk.TclError:
                    pass
                walk(child)

        walk(self)

    def _on_click(self, _event=None):
        if self.command:
            self.command()

    def set_selected(self, selected: bool):
        self.selected = selected
        if selected:
            self.configure(bg=CARD_SELECT, highlightbackground=ACCENT)
            self._set_children_bg(CARD_SELECT)
        else:
            self.configure(bg=CARD, highlightbackground=BORDER)
            self._set_children_bg(CARD)


def make_label(parent, text, fg=TEXT, font=FONT, bg=CARD, anchor="w", **kwargs):
    return tk.Label(parent, text=text, fg=fg, font=font, bg=bg, anchor=anchor, **kwargs)


def make_button(parent, text, command, bg=ACCENT, fg="#ffffff", font=FONT, width=None):
    btn = tk.Button(
        parent,
        text=text,
        command=command,
        bg=bg,
        fg=fg,
        font=font,
        relief="flat",
        bd=0,
        cursor="hand2",
        activebackground=ACCENT_HOVER,
        activeforeground="#ffffff",
        padx=12,
        pady=5,
        width=width,
    )
    return btn


# ---------------- 对话框 ----------------


class ProviderDialog(tk.Toplevel):
    """新增 / 编辑 API 服务商。"""

    def __init__(self, parent, provider=None, existing_ids=(), title="API 服务商"):
        super().__init__(parent)
        self.provider = provider
        self.existing_ids = set(existing_ids)
        self.result = None
        self.title(title)
        self.configure(bg=BG)
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self._build()
        if provider:
            self._fill(provider)
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_rooty() + 60
        self.geometry(f"+{x}+{y}")

    def _build(self):
        body = tk.Frame(self, bg=BG, padx=18, pady=14)
        body.pack(fill="both", expand=True)

        if not self.provider:
            make_label(body, "从预设快速创建（可选）", fg=MUTED, bg=BG).pack(anchor="w")
            self.preset_var = tk.StringVar(value="")
            self.preset_combo = ttk.Combobox(
                body,
                textvariable=self.preset_var,
                values=["自定义..."] + [f"{p['name']}  ({p['id']})" for p in PRESETS],
                state="readonly",
                width=46,
            )
            self.preset_combo.current(0)
            self.preset_combo.pack(fill="x", pady=(4, 10))
            self.preset_combo.bind("<<ComboboxSelected>>", self._on_preset)
        else:
            make_label(body, f"正在编辑：{self.provider['id']}", fg=ACCENT, bg=BG).pack(
                anchor="w", pady=(0, 10)
            )

        grid = tk.Frame(body, bg=BG)
        grid.pack(fill="x")

        def field(row, label, show=None):
            make_label(grid, label, fg=TEXT, bg=BG).grid(row=row, column=0, sticky="w", pady=5, padx=(0, 10))
            ent = tk.Entry(grid, width=48, font=FONT, bg=PANEL, fg=TEXT, insertbackground=TEXT,
                           relief="flat", highlightthickness=1, highlightbackground=BORDER,
                           highlightcolor=ACCENT, show=show)
            ent.grid(row=row, column=1, sticky="we", pady=5)
            return ent

        self.id_var = tk.StringVar()
        self.name_var = tk.StringVar()
        self.url_var = tk.StringVar()
        self.wire_var = tk.StringVar(value="chat")
        self.auth_var = tk.StringVar(value="token")
        self.token_var = tk.StringVar()
        self.env_var = tk.StringVar()
        self.brand_var = tk.StringVar(value="default")
        self.req_oa_var = tk.BooleanVar(value=False)
        self.show_token_var = tk.BooleanVar(value=False)
        self.query_var = tk.StringVar()
        self.headers_var = tk.StringVar()

        self.id_ent = field(0, "标识 ID（仅字母数字-_）")
        self.id_ent.configure(textvariable=self.id_var)
        self.name_ent = field(1, "显示名称")
        self.name_ent.configure(textvariable=self.name_var)
        self.url_ent = field(2, "Base URL")
        self.url_ent.configure(textvariable=self.url_var)

        make_label(grid, "接口类型 wire_api", fg=TEXT, bg=BG).grid(row=3, column=0, sticky="w", pady=5)
        self.wire_combo = ttk.Combobox(
            grid, textvariable=self.wire_var, values=list(codex_config.WIRE_APIS),
            state="readonly", width=46,
        )
        self.wire_combo.grid(row=3, column=1, sticky="we", pady=5)

        make_label(grid, "认证方式", fg=TEXT, bg=BG).grid(row=4, column=0, sticky="w", pady=5)
        self.auth_combo = ttk.Combobox(
            grid, textvariable=self.auth_var,
            values=["token", "env", "none"], state="readonly", width=46,
        )
        self.auth_combo.grid(row=4, column=1, sticky="we", pady=5)
        self.auth_combo.bind("<<ComboboxSelected>>", self._on_auth_change)

        self.token_ent = field(5, "API 令牌 (Bearer)")
        self.token_ent.configure(textvariable=self.token_var, show="*")
        self.show_token = tk.Checkbutton(
            grid, text="显示令牌", variable=self.show_token_var, command=self._toggle_token,
            bg=BG, fg=MUTED, activebackground=BG, activeforeground=MUTED,
            selectcolor=PANEL, font=FONT_SM, bd=0, highlightthickness=0,
        )
        self.show_token.grid(row=6, column=1, sticky="w", pady=(0, 4))

        self.env_ent = field(7, "环境变量名 env_key")
        self.env_ent.configure(textvariable=self.env_var)

        make_label(grid, "品牌 Logo", fg=TEXT, bg=BG).grid(row=8, column=0, sticky="w", pady=5)
        brand_names = [f"{v[0]}  ({k})" for k, v in codex_brands_sorted()]
        self.brand_combo = ttk.Combobox(grid, textvariable=self.brand_var, values=brand_names,
                                        state="readonly", width=46)
        self.brand_combo.grid(row=8, column=1, sticky="we", pady=5)
        self.brand_combo.bind("<<ComboboxSelected>>", lambda e: self._brand_text_to_key())

        self.req_oa = tk.Checkbutton(
            grid, text="需要 OpenAI 官方认证 (requires_openai_auth)",
            variable=self.req_oa_var, bg=BG, fg=TEXT, activebackground=BG,
            activeforeground=TEXT, selectcolor=PANEL, font=FONT, bd=0, highlightthickness=0,
        )
        self.req_oa.grid(row=9, column=1, sticky="w", pady=(6, 2))

        adv = tk.LabelFrame(body, text="高级（可选）", bg=BG, fg=MUTED, font=FONT_SM,
                            highlightbackground=BORDER, highlightthickness=1, bd=0)
        adv.pack(fill="x", pady=(10, 0))
        make_label(adv, "Query 参数（每行 key=value）", fg=MUTED, bg=BG, font=FONT_SM).pack(anchor="w", padx=8, pady=(6, 2))
        self.query_txt = tk.Text(adv, height=2, font=FONT_SM, bg=PANEL, fg=TEXT, insertbackground=TEXT,
                                 relief="flat", highlightthickness=1, highlightbackground=BORDER,
                                 highlightcolor=ACCENT)
        self.query_txt.pack(fill="x", padx=8, pady=(0, 6))
        make_label(adv, "HTTP 头（每行 Name: value）", fg=MUTED, bg=BG, font=FONT_SM).pack(anchor="w", padx=8, pady=(0, 2))
        self.headers_txt = tk.Text(adv, height=2, font=FONT_SM, bg=PANEL, fg=TEXT, insertbackground=TEXT,
                                   relief="flat", highlightthickness=1, highlightbackground=BORDER,
                                   highlightcolor=ACCENT)
        self.headers_txt.pack(fill="x", padx=8, pady=(0, 8))

        btns = tk.Frame(body, bg=BG)
        btns.pack(fill="x", pady=(14, 0))
        make_button(btns, "取消", self.destroy, bg=PANEL, fg=TEXT).pack(side="right", padx=(8, 0))
        make_button(btns, "保存", self._save).pack(side="right")

        self._on_auth_change()

    def _fill(self, p: dict):
        self.id_var.set(p["id"])
        self.name_var.set(p.get("name", ""))
        self.url_var.set(p.get("base_url", ""))
        self.wire_var.set(p.get("wire_api", "chat"))
        self.auth_var.set(p.get("auth_mode", "token"))
        self.token_var.set(p.get("token", ""))
        self.env_var.set(p.get("env_key", ""))
        self.req_oa_var.set(p.get("requires_openai_auth", False))
        brand = p.get("brand", "default")
        self.brand_var.set(f"{brand_display(brand)}  ({brand})")
        qp = p.get("query_params", {}) or {}
        self.query_txt.insert("1.0", "\n".join(f"{k}={v}" for k, v in qp.items()))
        self.headers_txt.insert("1.0", "\n".join(p.get("http_headers", []) or []))
        self._on_auth_change()

    def _brand_text_to_key(self):
        text = self.brand_var.get()
        for key, (name, _logo) in codex_brands_sorted():
            if f"{name}  ({key})" == text:
                self.brand_var.set(f"{name}  ({key})")
                return key
        return "default"

    def _on_preset(self, _event=None):
        text = self.preset_var.get()
        if not text or text.startswith("自定义"):
            return
        pid = text.rsplit("(", 1)[-1].rstrip(")")
        preset = next((p for p in PRESETS if p["id"] == pid), None)
        if not preset:
            return
        self.id_var.set(preset["id"])
        self.name_var.set(preset["name"])
        self.url_var.set(preset["base_url"])
        self.wire_var.set(preset["wire_api"])
        if preset.get("env_key"):
            self.auth_var.set("env")
            self.env_var.set(preset["env_key"])
        self.brand_var.set(f"{brand_display(preset['brand'])}  ({preset['brand']})")
        self.req_oa_var.set(preset.get("requires_openai_auth", False))
        self._on_auth_change()

    def _on_auth_change(self, _event=None):
        mode = self.auth_var.get()
        state = "normal" if mode == "token" else "disabled"
        self.token_ent.configure(state=state)
        self.show_token.configure(state=state)
        env_state = "normal" if mode == "env" else "disabled"
        self.env_ent.configure(state=env_state)

    def _toggle_token(self):
        self.token_ent.configure(show="" if self.show_token_var.get() else "*")

    def _save(self):
        pid = self.id_var.get().strip()
        if not re.fullmatch(r"[A-Za-z0-9_-]+", pid):
            messagebox.showerror("无法保存", "标识 ID 只能包含字母、数字、下划线和短横线。", parent=self)
            return
        if not self.provider and pid in self.existing_ids:
            messagebox.showerror("无法保存", f"标识 ID「{pid}」已存在。", parent=self)
            return
        name = self.name_var.get().strip() or pid
        base_url = self.url_var.get().strip()
        if not base_url:
            messagebox.showerror("无法保存", "请填写 Base URL。", parent=self)
            return
        query_params = {}
        for line in self.query_txt.get("1.0", "end").splitlines():
            line = line.strip()
            if not line:
                continue
            if "=" in line:
                k, v = line.split("=", 1)
                query_params[k.strip()] = v.strip()
        headers = [ln.strip() for ln in self.headers_txt.get("1.0", "end").splitlines() if ln.strip()]
        self.result = {
            "id": pid,
            "name": name,
            "base_url": base_url,
            "wire_api": self.wire_var.get(),
            "auth_mode": self.auth_var.get(),
            "token": self.token_var.get().strip(),
            "env_key": self.env_var.get().strip(),
            "requires_openai_auth": bool(self.req_oa_var.get()),
            "brand": self._brand_text_to_key(),
            "query_params": query_params,
            "http_headers": headers,
        }
        self.destroy()


class ModelDialog(tk.Toplevel):
    """新增 / 编辑模型。"""

    def __init__(self, parent, provider_name, model=None, existing_ids=()):
        super().__init__(parent)
        self.model = model
        self.existing_ids = set(existing_ids)
        self.result = None
        self.title("模型")
        self.configure(bg=BG)
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self._build()
        if model:
            self.id_var.set(model["id"])
            self.name_var.set(model.get("name", ""))
            self.desc_var.set(model.get("desc", ""))
            brand = model.get("brand", "default")
            self.brand_var.set(f"{brand_display(brand)}  ({brand})")
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_rooty() + 80
        self.geometry(f"+{x}+{y}")

    def _build(self):
        body = tk.Frame(self, bg=BG, padx=18, pady=14)
        body.pack(fill="both", expand=True)
        make_label(body, "模型 ID（发送给 API 的名称，例如 deepseek-chat）",
                   fg=MUTED, bg=BG, font=FONT_SM).pack(anchor="w")
        self.id_var = tk.StringVar()
        id_ent = tk.Entry(body, font=FONT, bg=PANEL, fg=TEXT, insertbackground=TEXT,
                          relief="flat", highlightthickness=1, highlightbackground=BORDER,
                          highlightcolor=ACCENT, width=52)
        id_ent.configure(textvariable=self.id_var)
        id_ent.pack(fill="x", pady=(4, 10))
        make_label(body, "显示名称", fg=MUTED, bg=BG, font=FONT_SM).pack(anchor="w")
        self.name_var = tk.StringVar()
        name_ent = tk.Entry(body, font=FONT, bg=PANEL, fg=TEXT, insertbackground=TEXT,
                            relief="flat", highlightthickness=1, highlightbackground=BORDER,
                            highlightcolor=ACCENT, width=52)
        name_ent.configure(textvariable=self.name_var)
        name_ent.pack(fill="x", pady=(4, 10))
        make_label(body, "描述（可选）", fg=MUTED, bg=BG, font=FONT_SM).pack(anchor="w")
        self.desc_var = tk.StringVar()
        desc_ent = tk.Entry(body, font=FONT, bg=PANEL, fg=TEXT, insertbackground=TEXT,
                            relief="flat", highlightthickness=1, highlightbackground=BORDER,
                            highlightcolor=ACCENT, width=52)
        desc_ent.configure(textvariable=self.desc_var)
        desc_ent.pack(fill="x", pady=(4, 10))
        make_label(body, "品牌 Logo", fg=MUTED, bg=BG, font=FONT_SM).pack(anchor="w")
        self.brand_var = tk.StringVar(value="default")
        brand_names = [f"{v[0]}  ({k})" for k, v in codex_brands_sorted()]
        self.brand_combo = ttk.Combobox(body, textvariable=self.brand_var, values=brand_names,
                                        state="readonly", width=50)
        self.brand_combo.pack(fill="x", pady=(4, 12))
        btns = tk.Frame(body, bg=BG)
        btns.pack(fill="x")
        make_button(btns, "取消", self.destroy, bg=PANEL, fg=TEXT).pack(side="right", padx=(8, 0))
        make_button(btns, "保存", self._save).pack(side="right")

    def _save(self):
        mid = self.id_var.get().strip()
        if not mid:
            messagebox.showerror("无法保存", "请填写模型 ID。", parent=self)
            return
        if not self.model and mid in self.existing_ids:
            messagebox.showerror("无法保存", f"模型 ID「{mid}」已存在。", parent=self)
            return
        text = self.brand_var.get()
        brand = "default"
        for key, (name, _logo) in codex_brands_sorted():
            if f"{name}  ({key})" == text:
                brand = key
                break
        self.result = {
            "id": mid,
            "name": self.name_var.get().strip() or mid,
            "brand": brand,
            "desc": self.desc_var.get().strip(),
        }
        self.destroy()


# ---------------- 主窗口 ----------------


def codex_brands_sorted():
    from presets import BRANDS

    return sorted(BRANDS.items(), key=lambda kv: kv[1][0])


class App:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.settings = load_settings()
        self.catalog = load_catalog()
        self.cfg_path = self._resolve_config_path()
        self.providers: list[dict] = []
        self.selected_provider: dict | None = None
        self.selected_model: dict | None = None
        self.logo_imgs: dict[str, tk.PhotoImage] = {}
        self._load_logos()
        self._build_ui()
        self.refresh()

    # ---------- 初始化 ----------

    def _resolve_config_path(self) -> str:
        saved = self.settings.get("config_path", "")
        if saved and os.path.exists(saved):
            return saved
        candidates = codex_config.find_candidate_paths()
        if candidates:
            return candidates[0]
        return os.path.join(os.path.expanduser("~"), ".codex", "config.toml")

    def _load_logos(self):
        for name in os.listdir(LOGO_DIR):
            if name.endswith(".png"):
                key = name[:-4]
                path = os.path.join(LOGO_DIR, name)
                try:
                    self.logo_imgs[key] = tk.PhotoImage(file=path)
                except tk.TclError:
                    pass
        if "default" not in self.logo_imgs:
            self.logo_imgs["default"] = tk.PhotoImage(width=1, height=1)

    def logo(self, brand: str) -> tk.PhotoImage:
        return self.logo_imgs.get(brand) or self.logo_imgs["default"]

    # ---------- 界面 ----------

    def _build_ui(self):
        self.root.title("Codex API 切换器")
        self.root.configure(bg=BG)
        self.root.minsize(980, 620)
        try:
            icon = os.path.join(PROJECT_DIR, "assets", "app_icon.png")
            if os.path.exists(icon):
                self._icon_img = tk.PhotoImage(file=icon)
                self.root.iconphoto(True, self._icon_img)
        except tk.TclError:
            pass

        top = tk.Frame(self.root, bg=PANEL, padx=16, pady=10)
        top.pack(fill="x")
        title_box = tk.Frame(top, bg=PANEL)
        title_box.pack(side="left")
        make_label(title_box, "Codex API 切换器", fg=TEXT, font=FONT_TITLE, bg=PANEL).pack(anchor="w")
        self.path_label = make_label(title_box, "", fg=MUTED, font=FONT_SM, bg=PANEL)
        self.path_label.pack(anchor="w", pady=(2, 0))
        top_btns = tk.Frame(top, bg=PANEL)
        top_btns.pack(side="right")
        make_button(top_btns, "重新加载", self.refresh, bg=PANEL, fg=TEXT, font=FONT_SM).pack(side="left", padx=4)
        make_button(top_btns, "选择配置文件", self._pick_config, bg=PANEL, fg=TEXT, font=FONT_SM).pack(side="left", padx=4)
        make_button(top_btns, "打开配置目录", self._open_config_dir, bg=PANEL, fg=TEXT, font=FONT_SM).pack(side="left", padx=4)

        main = tk.Frame(self.root, bg=BG, padx=12, pady=10)
        main.pack(fill="both", expand=True)

        # 左：服务商列表
        left = tk.Frame(main, bg=PANEL, padx=10, pady=10)
        left.pack(side="left", fill="y", padx=(0, 8))
        left_header = tk.Frame(left, bg=PANEL)
        left_header.pack(fill="x")
        make_label(left_header, "API 服务商", fg=TEXT, font=FONT_BOLD, bg=PANEL).pack(side="left")
        self.provider_list = ScrollFrame(left, bg=PANEL, width=330)
        self.provider_list.pack(fill="both", expand=True, pady=(8, 8))
        left_btns = tk.Frame(left, bg=PANEL)
        left_btns.pack(fill="x")
        make_button(left_btns, "＋ 添加", self._add_provider, bg=ACCENT, font=FONT_SM).pack(side="left")
        make_button(left_btns, "编辑", self._edit_provider, bg=PANEL, fg=TEXT, font=FONT_SM).pack(side="left", padx=6)
        make_button(left_btns, "删除", self._delete_provider, bg=PANEL, fg=DANGER, font=FONT_SM).pack(side="left")

        # 右：模型列表
        right = tk.Frame(main, bg=PANEL, padx=10, pady=10)
        right.pack(side="left", fill="both", expand=True)
        self.model_header = tk.Frame(right, bg=PANEL)
        self.model_header.pack(fill="x")
        self.model_title = make_label(self.model_header, "选择模型", fg=TEXT, font=FONT_BOLD, bg=PANEL)
        self.model_title.pack(anchor="w")
        self.model_sub = make_label(self.model_header, "", fg=MUTED, font=FONT_SM, bg=PANEL)
        self.model_sub.pack(anchor="w", pady=(2, 6))

        model_toolbar = tk.Frame(right, bg=PANEL)
        model_toolbar.pack(fill="x", pady=(0, 6))
        self.filter_var = tk.StringVar()
        filter_ent = tk.Entry(model_toolbar, textvariable=self.filter_var, font=FONT_SM, bg=BG,
                              fg=TEXT, insertbackground=TEXT, relief="flat", highlightthickness=1,
                              highlightbackground=BORDER, highlightcolor=ACCENT)
        filter_ent.pack(side="left", fill="x", expand=True, ipady=3)
        self.filter_var.trace_add("write", lambda *a: self.render_models())
        make_button(model_toolbar, "＋ 添加模型", self._add_model, bg=ACCENT, font=FONT_SM).pack(side="left", padx=(8, 0))
        make_button(model_toolbar, "编辑", self._edit_model, bg=PANEL, fg=TEXT, font=FONT_SM).pack(side="left", padx=6)
        make_button(model_toolbar, "删除", self._delete_model, bg=PANEL, fg=DANGER, font=FONT_SM).pack(side="left")

        self.model_list = ScrollFrame(right, bg=PANEL)
        self.model_list.pack(fill="both", expand=True)

        # 底部：审查模型 / 头像 / 状态
        bottom = tk.Frame(self.root, bg=PANEL, padx=14, pady=8)
        bottom.pack(fill="x")
        review_box = tk.Frame(bottom, bg=PANEL)
        review_box.pack(side="left")
        self.var_review = tk.BooleanVar(value=self.settings.get("sync_review", False))
        tk.Checkbutton(
            review_box, text="切换时同步更新审查模型", variable=self.var_review,
            bg=PANEL, fg=TEXT, activebackground=PANEL, activeforeground=TEXT,
            selectcolor=BG, font=FONT_SM, bd=0, highlightthickness=0,
        ).pack(side="left")
        self.review_combo = ttk.Combobox(review_box, state="readonly", width=42, font=FONT_SM)
        self.review_combo.pack(side="left", padx=(8, 16))

        self.var_avatar = tk.BooleanVar(value=self.settings.get("sync_avatar", False))
        tk.Checkbutton(
            bottom, text="同步桌面头像", variable=self.var_avatar,
            bg=PANEL, fg=TEXT, activebackground=PANEL, activeforeground=TEXT,
            selectcolor=BG, font=FONT_SM, bd=0, highlightthickness=0,
        ).pack(side="left")

        self.status_label = make_label(bottom, "", fg=MUTED, font=FONT_SM, bg=PANEL)
        self.status_label.pack(side="right")

        self._update_path_label()

    def _update_path_label(self):
        shown = self.cfg_path
        if len(shown) > 78:
            shown = "…" + shown[-77:]
        self.path_label.configure(text=f"配置文件：{shown}")

    # ---------- 数据加载 ----------

    def refresh(self, _event=None):
        try:
            if not os.path.exists(self.cfg_path):
                raise FileNotFoundError(self.cfg_path)
            doc = codex_config.load_document(self.cfg_path)
            self.providers = codex_config.list_providers(doc)
            for provider in self.providers:
                provider["brand"] = infer_brand(provider["id"], provider.get("name", ""))
            self.active = codex_config.get_active(doc)
        except Exception as exc:
            messagebox.showerror("读取配置失败", f"{exc}", parent=self.root)
            self.providers = []
            self.active = {"model_provider": "", "model": "", "review_model": ""}
        if not self.selected_provider or self.selected_provider["id"] not in [p["id"] for p in self.providers]:
            active_pid = self.active.get("model_provider", "")
            self.selected_provider = next(
                (p for p in self.providers if p["id"] == active_pid), self.providers[0] if self.providers else None
            )
        self._seed_catalog_if_needed()
        self.render_providers()
        self.render_models()
        self._update_review_combo()
        self._update_path_label()

    def _seed_catalog_if_needed(self):
        changed = False
        models_map = self.catalog.setdefault("models", {})
        for provider in self.providers:
            pid = provider["id"]
            if pid in models_map:
                continue
            seeded = []
            from presets import preset_by_id

            preset = preset_by_id(pid)
            if preset is None:
                preset = next(
                    (p for p in PRESETS if p.get("brand") == provider.get("brand")),
                    None,
                )
            if preset:
                seeded.extend(preset["models"])
            imported = codex_config.import_models_from_codex_catalog(pid)
            for m in imported:
                if all(m["id"] != s["id"] for s in seeded):
                    seeded.append(m)
            models_map[pid] = seeded
            changed = True
        if changed:
            save_catalog(self.catalog)

    def _models_of(self, provider_id: str) -> list[dict]:
        return self.catalog.get("models", {}).get(provider_id, [])

    # ---------- 渲染 ----------

    def render_providers(self):
        self.provider_list.clear()
        active_pid = self.active.get("model_provider", "")
        for provider in self.providers:
            card = Card(self.provider_list.inner, command=lambda p=provider: self._select_provider(p))
            card.pack(fill="x", padx=2, pady=3)
            row = tk.Frame(card, bg=CARD)
            row.pack(fill="x", padx=8, pady=6)
            logo = tk.Label(row, image=self.logo(provider.get("brand", "default")), bg=CARD)
            logo.pack(side="left")
            text_col = tk.Frame(row, bg=CARD)
            text_col.pack(side="left", fill="x", expand=True, padx=(8, 0))
            name_row = tk.Frame(text_col, bg=CARD)
            name_row.pack(fill="x")
            make_label(name_row, provider["name"], fg=TEXT, font=FONT_BOLD, bg=CARD).pack(side="left")
            if provider["id"] == active_pid:
                make_label(name_row, "● 当前", fg=SUCCESS, font=FONT_SM, bg=CARD).pack(side="left", padx=(8, 0))
            make_label(
                text_col,
                provider.get("base_url", ""),
                fg=MUTED, font=FONT_SM, bg=CARD,
            ).pack(anchor="w", pady=(2, 0))
            count = len(self._models_of(provider["id"]))
            make_label(
                text_col,
                f"{count} 个模型 · {provider.get('wire_api', 'chat')}",
                fg=MUTED, font=FONT_SM, bg=CARD,
            ).pack(anchor="w", pady=(1, 0))
            card._bind_children(card)
            card.set_selected(provider["id"] == (self.selected_provider or {}).get("id"))

    def render_models(self):
        self.model_list.clear()
        provider = self.selected_provider
        if not provider:
            self.model_title.configure(text="选择模型")
            self.model_sub.configure(text="左侧还没有 API 服务商，先点击「＋ 添加」。")
            return
        self.model_title.configure(text=f"{provider['name']} 的模型")
        self.model_sub.configure(text=f"{provider['base_url']}   ·   wire_api: {provider['wire_api']}")
        models = self._models_of(provider["id"])
        keyword = self.filter_var.get().strip().lower()
        if keyword:
            models = [m for m in models if keyword in m["id"].lower() or keyword in m.get("name", "").lower()]
        active_pid = self.active.get("model_provider", "")
        active_model = self.active.get("model", "") if active_pid == provider["id"] else None
        if not models:
            hint = tk.Frame(self.model_list.inner, bg=PANEL)
            hint.pack(fill="x", padx=2, pady=8)
            make_label(
                hint,
                "还没有模型。点右上角「＋ 添加模型」，填写 API 实际的模型 ID。",
                fg=MUTED, bg=PANEL, wraplength=420, justify="left",
            ).pack(anchor="w", padx=8, pady=6)
            return
        for model in models:
            is_active = model["id"] == active_model
            card = Card(
                self.model_list.inner,
                command=lambda m=model: self._select_model(m),
            )
            card.pack(fill="x", padx=2, pady=3)
            row = tk.Frame(card, bg=CARD)
            row.pack(fill="x", padx=10, pady=8)
            brand = model.get("brand") or provider.get("brand") or "default"
            logo = tk.Label(row, image=self.logo(brand), bg=CARD)
            logo.pack(side="left", padx=(0, 10))
            text_col = tk.Frame(row, bg=CARD)
            text_col.pack(side="left", fill="x", expand=True)
            name_row = tk.Frame(text_col, bg=CARD)
            name_row.pack(fill="x")
            make_label(name_row, model.get("name", model["id"]), fg=TEXT, font=FONT_BOLD, bg=CARD).pack(side="left")
            if is_active:
                make_label(name_row, "使用中", fg=SUCCESS, font=FONT_SM, bg=CARD).pack(side="left", padx=(10, 0))
            make_label(text_col, model["id"], fg=ACCENT, font=("Consolas", 9), bg=CARD).pack(anchor="w", pady=(2, 0))
            if model.get("desc"):
                make_label(text_col, model["desc"], fg=MUTED, font=FONT_SM, bg=CARD).pack(anchor="w", pady=(1, 0))
            btn_frame = tk.Frame(row, bg=CARD)
            btn_frame.pack(side="right", padx=(10, 0))
            if is_active:
                make_button(btn_frame, "使用中 ✓", lambda: None, bg=PANEL, fg=SUCCESS, font=FONT_SM).pack()
            else:
                make_button(
                    btn_frame, "切换", lambda m=model: self._switch_model(m), bg=ACCENT, font=FONT_SM
                ).pack()
            card._bind_children(card)
            card.set_selected(model["id"] == (self.selected_model or {}).get("id"))

    def _update_review_combo(self):
        items = [("（不修改审查模型）", None)]
        current = self.active.get("review_model", "")
        current_idx = 0
        idx = 1
        for provider in self.providers:
            for model in self._models_of(provider["id"]):
                qualified = f"{provider['id']}/{model['id']}"
                items.append((f"{model.get('name', model['id'])}  ({provider['name']} / {model['id']})", qualified))
                if current in (model["id"], qualified):
                    current_idx = idx
                idx += 1
        self.review_values = [it[1] for it in items]
        self.review_combo.configure(values=[it[0] for it in items])
        self.review_combo.current(current_idx)

    def _selected_review(self) -> str | None:
        if not self.var_review.get():
            return None
        idx = self.review_combo.current()
        if idx < 0 or idx >= len(self.review_values):
            return None
        return self.review_values[idx]

    # ---------- 交互 ----------

    def _select_provider(self, provider):
        self.selected_provider = provider
        self.selected_model = None
        self.filter_var.set("")
        self.render_providers()
        self.render_models()

    def _select_model(self, model):
        self.selected_model = model
        self.render_models()

    def _switch_model(self, model):
        provider = self.selected_provider
        if not provider:
            return
        review = self._selected_review()
        sync_avatar = bool(self.var_avatar.get())
        try:
            changed = codex_config.set_active(
                self.cfg_path, provider["id"], model["id"],
                review_qualified=review, sync_avatar=sync_avatar,
            )
        except Exception as exc:
            messagebox.showerror("切换失败", f"{exc}", parent=self.root)
            return
        self.settings["sync_review"] = bool(self.var_review.get())
        self.settings["sync_avatar"] = sync_avatar
        save_settings(self.settings)
        self.refresh()
        msg = f"已切换：{provider['name']} / {model.get('name', model['id'])}"
        if review:
            msg += "，审查模型同步更新"
        self.status_label.configure(text=msg + "　（新会话 / 重启 Codex 后生效）", fg=SUCCESS)

    def _pick_config(self):
        path = filedialog.askopenfilename(
            parent=self.root, title="选择 Codex 配置文件",
            filetypes=[("TOML 配置文件", "*.toml"), ("所有文件", "*.*")],
            initialfile="config.toml",
        )
        if path:
            self.cfg_path = path
            self.settings["config_path"] = path
            save_settings(self.settings)
            self.refresh()

    def _open_config_dir(self):
        directory = os.path.dirname(self.cfg_path)
        if os.path.isdir(directory):
            os.startfile(directory)

    def _add_provider(self):
        dlg = ProviderDialog(self.root, existing_ids=[p["id"] for p in self.providers])
        self.root.wait_window(dlg)
        if not dlg.result:
            return
        p = dlg.result
        try:
            codex_config.upsert_provider(self.cfg_path, p)
        except Exception as exc:
            messagebox.showerror("保存失败", f"{exc}", parent=self.root)
            return
        from presets import preset_by_id

        preset = preset_by_id(p["id"])
        models_map = self.catalog.setdefault("models", {})
        if p["id"] not in models_map:
            models_map[p["id"]] = list(preset["models"]) if preset else []
            save_catalog(self.catalog)
        self.selected_provider = next((x for x in self.providers if x["id"] == p["id"]), None)
        self.refresh()
        self.status_label.configure(text=f"已保存服务商：{p['name']}", fg=SUCCESS)

    def _edit_provider(self):
        provider = self.selected_provider
        if not provider:
            messagebox.showinfo("提示", "先在左侧选择要编辑的服务商。", parent=self.root)
            return
        dlg = ProviderDialog(self.root, provider=provider, existing_ids=[p["id"] for p in self.providers])
        self.root.wait_window(dlg)
        if not dlg.result:
            return
        p = dlg.result
        try:
            codex_config.upsert_provider(self.cfg_path, p)
        except Exception as exc:
            messagebox.showerror("保存失败", f"{exc}", parent=self.root)
            return
        self.refresh()
        self.status_label.configure(text=f"已更新服务商：{p['name']}", fg=SUCCESS)

    def _delete_provider(self):
        provider = self.selected_provider
        if not provider:
            messagebox.showinfo("提示", "先在左侧选择要删除的服务商。", parent=self.root)
            return
        if provider["id"] == self.active.get("model_provider", ""):
            messagebox.showwarning(
                "无法删除",
                "这是当前正在使用的服务商。请先切换到其它服务商，再回来删除。",
                parent=self.root,
            )
            return
        if not messagebox.askyesno(
            "确认删除",
            f"确定删除服务商「{provider['name']}」吗？\n将从 config.toml 删除 [model_providers.{provider['id']}]，\n并删除该服务商下的 {len(self._models_of(provider['id']))} 个模型记录。",
            parent=self.root,
        ):
            return
        try:
            codex_config.remove_provider(self.cfg_path, provider["id"])
        except Exception as exc:
            messagebox.showerror("删除失败", f"{exc}", parent=self.root)
            return
        self.catalog.get("models", {}).pop(provider["id"], None)
        save_catalog(self.catalog)
        self.selected_provider = None
        self.refresh()
        self.status_label.configure(text=f"已删除：{provider['name']}", fg=SUCCESS)

    def _add_model(self):
        provider = self.selected_provider
        if not provider:
            messagebox.showinfo("提示", "先在左侧选择一个服务商。", parent=self.root)
            return
        dlg = ModelDialog(self.root, provider["name"], existing_ids=[m["id"] for m in self._models_of(provider["id"])])
        self.root.wait_window(dlg)
        if not dlg.result:
            return
        self.catalog.setdefault("models", {}).setdefault(provider["id"], []).append(dlg.result)
        save_catalog(self.catalog)
        self.render_models()
        self.status_label.configure(text=f"已添加模型：{dlg.result['name']}", fg=SUCCESS)

    def _edit_model(self):
        provider = self.selected_provider
        model = self.selected_model
        if not provider or not model:
            messagebox.showinfo("提示", "先在右侧选择一个模型。", parent=self.root)
            return
        dlg = ModelDialog(
            self.root, provider["name"], model=model,
            existing_ids=[m["id"] for m in self._models_of(provider["id"]) if m["id"] != model["id"]],
        )
        self.root.wait_window(dlg)
        if not dlg.result:
            return
        models = self._models_of(provider["id"])
        for i, m in enumerate(models):
            if m["id"] == model["id"]:
                models[i] = dlg.result
                break
        save_catalog(self.catalog)
        self.render_models()
        self.status_label.configure(text=f"已更新模型：{dlg.result['name']}", fg=SUCCESS)

    def _delete_model(self):
        provider = self.selected_provider
        model = self.selected_model
        if not provider or not model:
            messagebox.showinfo("提示", "先在右侧选择一个模型。", parent=self.root)
            return
        if model["id"] == self.active.get("model", "") and provider["id"] == self.active.get("model_provider", ""):
            messagebox.showwarning("无法删除", "这是当前正在使用的模型。请先切换其它模型，再回来删除。", parent=self.root)
            return
        if not messagebox.askyesno("确认删除", f"确定删除模型「{model.get('name', model['id'])}」吗？", parent=self.root):
            return
        models = self._models_of(provider["id"])
        self.catalog["models"][provider["id"]] = [m for m in models if m["id"] != model["id"]]
        save_catalog(self.catalog)
        self.selected_model = None
        self.render_models()
        self.status_label.configure(text=f"已删除模型：{model['id']}", fg=SUCCESS)


def main():
    setup_dpi()
    root = tk.Tk()
    try:
        root.tk.call("tk", "scaling", root.winfo_fpixels("1i") / 72.0)
    except tk.TclError:
        pass
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    style.configure("TCombobox", fieldbackground=PANEL, background=PANEL, foreground=TEXT,
                    arrowcolor=TEXT, bordercolor=BORDER, lightcolor=BORDER, darkcolor=BORDER,
                    selectbackground=ACCENT, selectforeground="#ffffff", padding=3)
    style.map("TCombobox", fieldbackground=[("readonly", PANEL)], foreground=[("readonly", TEXT)])
    style.configure("Vertical.TScrollbar", background=PANEL, troughcolor=BG, bordercolor=BG,
                    arrowcolor=MUTED)
    style.map("Vertical.TScrollbar", background=[("active", CARD_HOVER)])
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
