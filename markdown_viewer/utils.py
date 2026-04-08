#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
工具函数模块
"""

import os
import sys
import re
import hashlib
from datetime import datetime


APP_NAME = "MarkdownViewer"
APP_VERSION = "2.0.0"
DEFAULT_THEME = "light"

MARKDOWN_EXTENSIONS = [
    ".md",
    ".markdown",
    ".mdown",
    ".mkdn",
    ".mkd",
    ".mdwn",
    ".mdtxt",
    ".mdtext",
]

FILE_FILTERS = {
    "markdown": "Markdown Files (*.md *.markdown *.mdown *.mkdn *.mkd *.mdwn *.mdtxt *.mdtext)",
    "text": "Text Files (*.txt)",
    "all": "All Files (*.*)",
}


def get_file_extension(file_path):
    """获取文件扩展名（小写）"""
    _, ext = os.path.splitext(file_path)
    return ext.lower()


def is_markdown_file(file_path):
    """检查是否为Markdown文件"""
    return get_file_extension(file_path) in MARKDOWN_EXTENSIONS


def get_file_name(file_path):
    """获取文件名（不含路径）"""
    return os.path.basename(file_path)


def get_file_name_without_ext(file_path):
    """获取不含扩展名的文件名"""
    return os.path.splitext(get_file_name(file_path))[0]


def format_file_size(size):
    """格式化文件大小"""
    for unit in ["B", "KB", "MB", "GB"]:
        if size < 1024.0:
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{size:.1f} TB"


def format_datetime(dt=None):
    """格式化日期时间"""
    if dt is None:
        dt = datetime.now()
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def compute_file_hash(file_path):
    """计算文件的MD5哈希值"""
    hash_md5 = hashlib.md5()
    try:
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    except Exception:
        return None


def sanitize_filename(filename):
    """清理文件名，移除非法字符"""
    return re.sub(r'[<>:"/\\|?*]', "_", filename)


def escape_html(text):
    """转义HTML特殊字符"""
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&#39;")
    )


def unescape_html(text):
    """反转义HTML"""
    return (
        text.replace("&amp;", "&")
        .replace("&lt;", "<")
        .replace("&gt;", ">")
        .replace("&quot;", '"')
        .replace("&#39;", "'")
    )


def extract_headings(markdown_text):
    """从Markdown文本中提取标题"""
    headings = []
    lines = markdown_text.split("\n")
    for line in lines:
        match = re.match(r"^(#{1,6})\s+(.+)$", line.strip())
        if match:
            level = len(match.group(1))
            text = match.group(2).strip()
            headings.append({"level": level, "text": text})
    return headings


def generate_anchor(text):
    """从文本生成锚点ID"""
    anchor = text.lower()
    anchor = re.sub(r"[^\w\u4e00-\u9fff-]", "", anchor)
    anchor = anchor.replace(" ", "-")
    return anchor


def find_resource_file(filename):
    """查找资源文件，优先在exe同目录，然后在打包临时目录，最后在py同目录"""
    if getattr(sys, "frozen", False):
        exe_dir = os.path.dirname(sys.executable)

        exe_file_path = os.path.join(exe_dir, filename)
        if os.path.exists(exe_file_path):
            return exe_file_path

        bundle_dir = getattr(sys, "_MEIPASS", None)
        if bundle_dir:
            bundle_file_path = os.path.join(bundle_dir, filename)
            if os.path.exists(bundle_file_path):
                return bundle_file_path
    else:
        script_dir = os.path.dirname(os.path.abspath(sys.argv[0]))

        script_file_path = os.path.join(script_dir, filename)
        if os.path.exists(script_file_path):
            return script_file_path

    return None


def get_resource_path(filename):
    """获取资源文件的完整路径，如果不存在返回None"""
    return find_resource_file(filename)


def read_file_encoding(file_path, encodings=["utf-8", "gbk", "gb2312", "utf-16"]):
    """尝试多种编码读取文件"""
    for encoding in encodings:
        try:
            with open(file_path, "r", encoding=encoding) as f:
                return f.read(), encoding
        except (UnicodeDecodeError, LookupError):
            continue

    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read(), "utf-8 (with errors)"


def write_file_encoding(file_path, content, encoding="utf-8"):
    """写入文件（指定编码）"""
    with open(file_path, "w", encoding=encoding) as f:
        f.write(content)


def debounce(delay):
    """防抖装饰器工厂"""
    import threading
    from functools import wraps

    def decorator(func):
        timer = [None]

        @wraps(func)
        def debounced(*args, **kwargs):
            def call_it():
                func(*args, **kwargs)

            if timer[0]:
                timer[0].cancel()
            timer[0] = threading.Timer(delay / 1000.0, call_it)
            timer[0].start()

        return debounced

    return decorator


def throttle(delay):
    """节流装饰器工厂"""
    from functools import wraps

    def decorator(func):
        last_time = [None]

        @wraps(func)
        def throttled(*args, **kwargs):
            now = datetime.now()
            if (
                last_time[0] is None
                or (now - last_time[0]).total_seconds() * 1000 >= delay
            ):
                last_time[0] = now
                func(*args, **kwargs)

        return throttled

    return decorator
