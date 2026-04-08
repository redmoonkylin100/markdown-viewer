#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置管理器模块
"""

import os
import json
import sys
from utils import DEFAULT_THEME, find_resource_file


class ConfigManager:
    """配置管理器"""

    DEFAULT_CONFIG = {
        "theme": DEFAULT_THEME,
        "zoom_level": 100,
        "window": {
            "width": 1200,
            "height": 800,
            "x": 100,
            "y": 100,
            "maximized": False,
            "fullscreen": False,
        },
        "editor": {
            "font_family": "Consolas",
            "font_size": 11,
            "tab_width": 4,
            "word_wrap": True,
            "line_numbers": True,
            "auto_save": True,
            "auto_save_interval": 30,
            "visible": True,
        },
        "outline": {
            "visible": True,
        },
        "recent_files": {"max_count": 10, "show_in_menu": True},
    }

    def __init__(self):
        self.config_file = None
        self.history_file = None
        self.config = {}
        self.history = {}
        self.init_files()
        self.load()

    def init_files(self):
        """初始化配置文件路径"""
        if getattr(sys, "frozen", False):
            base_dir = os.path.dirname(sys.executable)
        else:
            base_dir = os.path.dirname(os.path.abspath(sys.argv[0]))

        self.config_file = os.path.join(base_dir, "config.json")
        self.history_file = os.path.join(base_dir, "history.json")

    def load(self):
        """加载配置"""
        self.load_config()
        self.load_history()

    def load_config(self):
        """加载配置文件"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, "r", encoding="utf-8") as f:
                    self.config = json.load(f)
                self.config = self._merge_with_defaults(
                    self.config, self.DEFAULT_CONFIG
                )
            except Exception as e:
                print(f"加载配置文件失败: {e}")
                self.config = self.DEFAULT_CONFIG.copy()
        else:
            self.config = self.DEFAULT_CONFIG.copy()

    def load_history(self):
        """加载历史记录"""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, "r", encoding="utf-8") as f:
                    self.history = json.load(f)
            except Exception as e:
                print(f"加载历史记录失败: {e}")
                self.history = self._default_history()
        else:
            self.history = self._default_history()

    def _default_history(self):
        """获取默认历史记录"""
        return {"recent_files": [], "web_history": [], "last_directory": "", "window_state": {}}

    def _merge_with_defaults(self, config, defaults):
        """合并配置与默认配置"""
        result = defaults.copy()
        for key, value in config.items():
            if (
                key in result
                and isinstance(result[key], dict)
                and isinstance(value, dict)
            ):
                result[key] = self._merge_with_defaults(value, result[key])
            else:
                result[key] = value
        return result

    def save(self):
        """保存配置"""
        try:
            with open(self.config_file, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"保存配置文件失败: {e}")

    def save_history(self):
        """保存历史记录"""
        try:
            with open(self.history_file, "w", encoding="utf-8") as f:
                json.dump(self.history, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"保存历史记录失败: {e}")

    def get(self, key, default=None):
        """获取配置值"""
        keys = key.split(".")
        value = self.config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value

    def set(self, key, value):
        """设置配置值"""
        keys = key.split(".")
        config = self.config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value

    def add_recent_file(self, file_path):
        """添加最近文件"""
        recent_files = self.history.get("recent_files", [])

        if file_path in recent_files:
            recent_files.remove(file_path)

        recent_files.insert(0, file_path)

        max_count = self.get("recent_files.max_count", 10)
        recent_files = recent_files[:max_count]

        self.history["recent_files"] = recent_files
        self.save_history()

    def get_recent_files(self):
        """获取最近文件列表"""
        files = self.history.get("recent_files", [])
        valid_files = [f for f in files if os.path.exists(f)]

        if len(valid_files) != len(files):
            self.history["recent_files"] = valid_files
            self.save_history()

        return valid_files

    def clear_recent_files(self):
        """清除最近文件"""
        self.history["recent_files"] = []
        self.save_history()

    def get_window_state(self):
        """获取窗口状态"""
        return self.history.get("window_state", {})

    def set_window_state(self, state):
        """设置窗口状态"""
        self.history["window_state"] = state
        self.save_history()

    def get_last_directory(self):
        """获取最后打开的目录"""
        return self.history.get("last_directory", "")

    def set_last_directory(self, directory):
        """设置最后打开的目录"""
        self.history["last_directory"] = directory
        self.save_history()

    def add_web_history(self, url, title=None):
        """添加网页历史记录"""
        web_history = self.history.get("web_history", [])
        
        # 移除已存在的相同URL
        web_history = [item for item in web_history if item.get("url") != url]
        
        # 添加新的历史记录
        import time
        history_item = {
            "url": url,
            "title": title or url,
            "timestamp": time.time()
        }
        web_history.insert(0, history_item)
        
        # 限制历史记录数量
        max_history = 50  # 最多保存50条历史记录
        web_history = web_history[:max_history]
        
        self.history["web_history"] = web_history
        self.save_history()

    def get_web_history(self):
        """获取网页历史记录"""
        return self.history.get("web_history", [])

    def clear_web_history(self):
        """清除网页历史记录"""
        self.history["web_history"] = []
        self.save_history()


config_manager = ConfigManager()
