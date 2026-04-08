#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
主题管理器模块
"""

from PyQt6.QtGui import QPalette, QColor
from PyQt6.QtCore import Qt
import random


THEMES = {
    "light": {
        "name": "浅色经典",
        "type": "light",
        "font_family": "Microsoft YaHei",
        "font_size": 12,
        "font_weight": "normal",
        "editor_bg": "#f8f9fa",
        "editor_fg": "#333333",
        "editor_line": "#e9ecef",
        "editor_selection": "#cce8ff",
        "preview_bg": "#f8f9fa",
        "preview_fg": "#333333",
        "preview_link": "#0066cc",
        "preview_code_bg": "#f1f3f4",
        "preview_border": "#dee2e6",
        "toolbar_bg": "#f1f3f4",
        "menu_bg": "#f1f3f4",
        "statusbar_bg": "#e9ecef",
        "tab_bg": "#dee2e6",
        "tab_selected": "#f8f9fa",
        "button_bg": "#dee2e6",
        "button_fg": "#333333",
        "gradient": False,
        "accent": "#0066cc",
        "description": "简约经典的浅色主题，适合长时间阅读和编辑",
    },
    "azure": {
        "name": "天空蓝",
        "type": "light",
        "font_family": "Segoe UI",
        "font_size": 13,
        "font_weight": "500",
        "editor_bg": "#f8fafd",
        "editor_fg": "#2c3e50",
        "editor_line": "#e8f4fc",
        "editor_selection": "#b3d7ff",
        "preview_bg": "#f8fafd",
        "preview_fg": "#2c3e50",
        "preview_link": "#3498db",
        "preview_code_bg": "#e8f4fc",
        "preview_border": "#b3d7ff",
        "toolbar_bg": "#e8f4fc",
        "menu_bg": "#e8f4fc",
        "statusbar_bg": "#d4ecf9",
        "tab_bg": "#d4ecf9",
        "tab_selected": "#f8fafd",
        "button_bg": "#b3d7ff",
        "button_fg": "#2c3e50",
        "gradient": True,
        "gradient_start": "#e3f2fd",
        "gradient_end": "#bbdefb",
        "accent": "#3498db",
        "description": "清新明亮的天空蓝主题，带来宁静舒适的编辑体验",
    },
    "mint": {
        "name": "清新绿",
        "type": "light",
        "font_family": "Microsoft YaHei",
        "font_size": 12,
        "font_weight": "500",
        "editor_bg": "#f8faf9",
        "editor_fg": "#2d3436",
        "editor_line": "#e8fbe8",
        "editor_selection": "#c6f6c6",
        "preview_bg": "#f8faf9",
        "preview_fg": "#2d3436",
        "preview_link": "#00b894",
        "preview_code_bg": "#e8fbe8",
        "preview_border": "#c6f6c6",
        "toolbar_bg": "#e8fbe8",
        "menu_bg": "#e8fbe8",
        "statusbar_bg": "#d4f6d4",
        "tab_bg": "#d4f6d4",
        "tab_selected": "#f8faf9",
        "button_bg": "#c6f6c6",
        "button_fg": "#2d3436",
        "gradient": True,
        "gradient_start": "#e8f5e8",
        "gradient_end": "#c8e6c9",
        "accent": "#00b894",
        "description": "充满生机的绿色主题，给人耳目一新的感觉",
    },
    "sunset": {
        "name": "日落橙",
        "type": "light",
        "font_family": "Georgia",
        "font_size": 11,
        "font_weight": "600",
        "editor_bg": "#fcf8f5",
        "editor_fg": "#2d3436",
        "editor_line": "#ffe8d6",
        "editor_selection": "#ffccbc",
        "preview_bg": "#fcf8f5",
        "preview_fg": "#2d3436",
        "preview_link": "#e67e22",
        "preview_code_bg": "#ffe8d6",
        "preview_border": "#ffccbc",
        "toolbar_bg": "#ffe8d6",
        "menu_bg": "#ffe8d6",
        "statusbar_bg": "#ffd6c0",
        "tab_bg": "#ffd6c0",
        "tab_selected": "#fcf8f5",
        "button_bg": "#ffccbc",
        "button_fg": "#2d3436",
        "gradient": True,
        "gradient_start": "#fff8e1",
        "gradient_end": "#ffe0b2",
        "accent": "#e67e22",
        "description": "温暖的日落橙主题，营造温馨舒适的编辑环境",
    },
    "sakura": {
        "name": "樱花粉",
        "type": "light",
        "font_family": "Microsoft YaHei Light",
        "font_size": 10,
        "font_weight": "400",
        "editor_bg": "#fcf9fb",
        "editor_fg": "#4a4a4a",
        "editor_line": "#ffeef2",
        "editor_selection": "#ffd1dc",
        "preview_bg": "#fcf9fb",
        "preview_fg": "#4a4a4a",
        "preview_link": "#e91e63",
        "preview_code_bg": "#ffeef2",
        "preview_border": "#ffd1dc",
        "toolbar_bg": "#ffeef2",
        "menu_bg": "#ffeef2",
        "statusbar_bg": "#ffe4eb",
        "tab_bg": "#ffe4eb",
        "tab_selected": "#fcf9fb",
        "button_bg": "#ffd1dc",
        "button_fg": "#4a4a4a",
        "gradient": True,
        "gradient_start": "#fce4ec",
        "gradient_end": "#f8bbd9",
        "accent": "#e91e63",
        "description": "浪漫的樱花粉主题，适合女性用户和创意写作",
    },
    "dark": {
        "name": "深色经典",
        "type": "dark",
        "font_family": "Microsoft YaHei",
        "font_size": 12,
        "font_weight": "normal",
        "editor_bg": "#2a2a2a",
        "editor_fg": "#d4d4d4",
        "editor_line": "#333333",
        "editor_selection": "#264f78",
        "preview_bg": "#2a2a2a",
        "preview_fg": "#d4d4d4",
        "preview_link": "#569cd6",
        "preview_code_bg": "#333333",
        "preview_border": "#404040",
        "toolbar_bg": "#333333",
        "menu_bg": "#333333",
        "statusbar_bg": "#007acc",
        "tab_bg": "#333333",
        "tab_selected": "#2a2a2a",
        "button_bg": "#404040",
        "button_fg": "#d4d4d4",
        "gradient": False,
        "accent": "#569cd6",
        "description": "经典的深色主题，减少眼睛疲劳，适合夜间使用",
    },
    "night": {
        "name": "深夜蓝",
        "type": "dark",
        "font_family": "Consolas",
        "font_size": 13,
        "font_weight": "500",
        "editor_bg": "#1a1a2e",
        "editor_fg": "#c9d1d9",
        "editor_line": "#24243e",
        "editor_selection": "#1f6feb",
        "preview_bg": "#1a1a2e",
        "preview_fg": "#c9d1d9",
        "preview_link": "#58a6ff",
        "preview_code_bg": "#24243e",
        "preview_border": "#303048",
        "toolbar_bg": "#24243e",
        "menu_bg": "#24243e",
        "statusbar_bg": "#101020",
        "tab_bg": "#24243e",
        "tab_selected": "#1a1a2e",
        "button_bg": "#303048",
        "button_fg": "#c9d1d9",
        "gradient": True,
        "gradient_start": "#1a1a2e",
        "gradient_end": "#24243e",
        "accent": "#58a6ff",
        "description": "深邃的深夜蓝主题，营造专业的编程环境",
    },
    "carbon": {
        "name": "炭灰色",
        "type": "dark",
        "font_family": "Courier New",
        "font_size": 11,
        "font_weight": "600",
        "editor_bg": "#252525",
        "editor_fg": "#e0e0e0",
        "editor_line": "#303030",
        "editor_selection": "#404040",
        "preview_bg": "#252525",
        "preview_fg": "#e0e0e0",
        "preview_link": "#8abeb7",
        "preview_code_bg": "#303030",
        "preview_border": "#3a3a3a",
        "toolbar_bg": "#303030",
        "menu_bg": "#303030",
        "statusbar_bg": "#3a3a3a",
        "tab_bg": "#303030",
        "tab_selected": "#252525",
        "button_bg": "#3a3a3a",
        "button_fg": "#e0e0e0",
        "gradient": True,
        "gradient_start": "#2a2a2a",
        "gradient_end": "#3a3a3a",
        "accent": "#8abeb7",
        "description": "沉稳的炭灰色主题，适合专注编程和写作",
    },
    "purple": {
        "name": "紫罗兰",
        "type": "dark",
        "font_family": "Segoe UI",
        "font_size": 12,
        "font_weight": "500",
        "editor_bg": "#2a2a3e",
        "editor_fg": "#cdd6f4",
        "editor_line": "#333344",
        "editor_selection": "#585b70",
        "preview_bg": "#2a2a3e",
        "preview_fg": "#cdd6f4",
        "preview_link": "#cba6f7",
        "preview_code_bg": "#333344",
        "preview_border": "#404055",
        "toolbar_bg": "#333344",
        "menu_bg": "#333344",
        "statusbar_bg": "#1a1a2e",
        "tab_bg": "#333344",
        "tab_selected": "#2a2a3e",
        "button_bg": "#404055",
        "button_fg": "#cdd6f4",
        "gradient": True,
        "gradient_start": "#2a2a3e",
        "gradient_end": "#333344",
        "accent": "#cba6f7",
        "description": "神秘的紫罗兰主题，激发创意和灵感",
    },
    "forest": {
        "name": "森林绿",
        "type": "dark",
        "font_family": "Trebuchet MS",
        "font_size": 12,
        "font_weight": "500",
        "editor_bg": "#253525",
        "editor_fg": "#d4e4d4",
        "editor_line": "#304030",
        "editor_selection": "#3a5a3a",
        "preview_bg": "#253525",
        "preview_fg": "#d4e4d4",
        "preview_link": "#a3d9a3",
        "preview_code_bg": "#304030",
        "preview_border": "#3a5a3a",
        "toolbar_bg": "#304030",
        "menu_bg": "#304030",
        "statusbar_bg": "#1a2a1a",
        "tab_bg": "#304030",
        "tab_selected": "#253525",
        "button_bg": "#3a5a3a",
        "button_fg": "#d4e4d4",
        "gradient": True,
        "gradient_start": "#253525",
        "gradient_end": "#304030",
        "accent": "#a3d9a3",
        "description": "宁静的森林绿主题，带来自然舒适的感觉",
    },
    "midnight": {
        "name": "午夜蓝",
        "type": "dark",
        "font_family": "Consolas",
        "font_size": 14,
        "font_weight": "600",
        "editor_bg": "#1a1a2e",
        "editor_fg": "#c9d1d9",
        "editor_line": "#24243e",
        "editor_selection": "#21262d",
        "preview_bg": "#1a1a2e",
        "preview_fg": "#c9d1d9",
        "preview_link": "#58a6ff",
        "preview_code_bg": "#24243e",
        "preview_border": "#303048",
        "toolbar_bg": "#24243e",
        "menu_bg": "#24243e",
        "statusbar_bg": "#1a1a2e",
        "tab_bg": "#24243e",
        "tab_selected": "#1a1a2e",
        "button_bg": "#303048",
        "button_fg": "#c9d1d9",
        "gradient": True,
        "gradient_start": "#1a1a2e",
        "gradient_end": "#24243e",
        "accent": "#58a6ff",
        "description": "专业的午夜蓝主题，适合长时间编程工作",
    },
    "charcoal": {
        "name": "炭黑色",
        "type": "dark",
        "font_family": "Courier New",
        "font_size": 12,
        "font_weight": "700",
        "editor_bg": "#252525",
        "editor_fg": "#e0e0e0",
        "editor_line": "#303030",
        "editor_selection": "#404040",
        "preview_bg": "#252525",
        "preview_fg": "#e0e0e0",
        "preview_link": "#8abeb7",
        "preview_code_bg": "#303030",
        "preview_border": "#3a3a3a",
        "toolbar_bg": "#303030",
        "menu_bg": "#303030",
        "statusbar_bg": "#3a3a3a",
        "tab_bg": "#303030",
        "tab_selected": "#252525",
        "button_bg": "#3a3a3a",
        "button_fg": "#e0e0e0",
        "gradient": True,
        "gradient_start": "#2a2a2a",
        "gradient_end": "#3a3a3a",
        "accent": "#8abeb7",
        "description": "高对比度的炭黑色主题，适合代码阅读和编辑",
    },
    "amethyst": {
        "name": "紫水晶",
        "type": "dark",
        "font_family": "Segoe UI",
        "font_size": 14,
        "font_weight": "500",
        "editor_bg": "#2a2a3e",
        "editor_fg": "#cdd6f4",
        "editor_line": "#333344",
        "editor_selection": "#585b70",
        "preview_bg": "#2a2a3e",
        "preview_fg": "#cdd6f4",
        "preview_link": "#cba6f7",
        "preview_code_bg": "#333344",
        "preview_border": "#404055",
        "toolbar_bg": "#333344",
        "menu_bg": "#333344",
        "statusbar_bg": "#1a1a2e",
        "tab_bg": "#333344",
        "tab_selected": "#2a2a3e",
        "button_bg": "#404055",
        "button_fg": "#cdd6f4",
        "gradient": True,
        "gradient_start": "#2a2a3e",
        "gradient_end": "#333344",
        "accent": "#cba6f7",
        "description": "优雅的紫水晶主题，适合创意写作和设计工作",
    },
    "ocean": {
        "name": "深海蓝",
        "type": "dark",
        "font_family": "Arial",
        "font_size": 13,
        "font_weight": "400",
        "editor_bg": "#1a2a3a",
        "editor_fg": "#c0d8e0",
        "editor_line": "#2a3a4a",
        "editor_selection": "#3a4a5a",
        "preview_bg": "#1a2a3a",
        "preview_fg": "#c0d8e0",
        "preview_link": "#00b8d4",
        "preview_code_bg": "#2a3a4a",
        "preview_border": "#3a4a5a",
        "toolbar_bg": "#2a3a4a",
        "menu_bg": "#2a3a4a",
        "statusbar_bg": "#0a1a2a",
        "tab_bg": "#2a3a4a",
        "tab_selected": "#1a2a3a",
        "button_bg": "#3a4a5a",
        "button_fg": "#c0d8e0",
        "gradient": True,
        "gradient_start": "#1a2a3a",
        "gradient_end": "#2a3a4a",
        "accent": "#00b8d4",
        "description": "深邃的深海蓝主题，带来宁静专注的工作环境",
    },
    "neon": {
        "name": "霓虹紫",
        "type": "dark",
        "font_family": "Segoe UI",
        "font_size": 13,
        "font_weight": "600",
        "editor_bg": "#1a1a3a",
        "editor_fg": "#f0f0ff",
        "editor_line": "#2a2a4a",
        "editor_selection": "#4a249a",
        "preview_bg": "#1a1a3a",
        "preview_fg": "#f0f0ff",
        "preview_link": "#ff00ff",
        "preview_code_bg": "#2a2a4a",
        "preview_border": "#3a3a5a",
        "toolbar_bg": "#2a2a4a",
        "menu_bg": "#2a2a4a",
        "statusbar_bg": "#0a0a2a",
        "tab_bg": "#2a2a4a",
        "tab_selected": "#1a1a3a",
        "button_bg": "#3a3a5a",
        "button_fg": "#f0f0ff",
        "gradient": True,
        "gradient_start": "#1a1a3a",
        "gradient_end": "#2a2a4a",
        "accent": "#ff00ff",
        "description": "炫酷的霓虹紫主题，充满未来感和科技感",
    },
    "sunrise": {
        "name": "日出金",
        "type": "light",
        "font_family": "Georgia",
        "font_size": 12,
        "font_weight": "500",
        "editor_bg": "#fcf8f0",
        "editor_fg": "#5a4b3c",
        "editor_line": "#fff0d0",
        "editor_selection": "#ffd700",
        "preview_bg": "#fcf8f0",
        "preview_fg": "#5a4b3c",
        "preview_link": "#e6a23c",
        "preview_code_bg": "#fff0d0",
        "preview_border": "#ffd700",
        "toolbar_bg": "#fff0d0",
        "menu_bg": "#fff0d0",
        "statusbar_bg": "#ffe8b0",
        "tab_bg": "#ffe8b0",
        "tab_selected": "#fcf8f0",
        "button_bg": "#ffd700",
        "button_fg": "#5a4b3c",
        "gradient": True,
        "gradient_start": "#fff8e1",
        "gradient_end": "#ffe082",
        "accent": "#e6a23c",
        "description": "温暖的日出金主题，带来积极向上的工作氛围",
    },
    "candy": {
        "name": "糖果粉",
        "type": "light",
        "font_family": "Microsoft YaHei Light",
        "font_size": 11,
        "font_weight": "400",
        "editor_bg": "#fcf5f7",
        "editor_fg": "#5a4a4a",
        "editor_line": "#ffecef",
        "editor_selection": "#ffc0cb",
        "preview_bg": "#fcf5f7",
        "preview_fg": "#5a4a4a",
        "preview_link": "#ff69b4",
        "preview_code_bg": "#ffecef",
        "preview_border": "#ffc0cb",
        "toolbar_bg": "#ffecef",
        "menu_bg": "#ffecef",
        "statusbar_bg": "#ffe4e1",
        "tab_bg": "#ffe4e1",
        "tab_selected": "#fcf5f7",
        "button_bg": "#ffc0cb",
        "button_fg": "#5a4a4a",
        "gradient": True,
        "gradient_start": "#ffebee",
        "gradient_end": "#ffcdd2",
        "accent": "#ff69b4",
        "description": "甜蜜的糖果粉主题，适合女性用户和创意写作",
    },
    "space": {
        "name": "太空灰",
        "type": "dark",
        "font_family": "Consolas",
        "font_size": 13,
        "font_weight": "500",
        "editor_bg": "#202020",
        "editor_fg": "#e0e0e0",
        "editor_line": "#2a2a2a",
        "editor_selection": "#3a3a3a",
        "preview_bg": "#202020",
        "preview_fg": "#e0e0e0",
        "preview_link": "#90caf9",
        "preview_code_bg": "#2a2a2a",
        "preview_border": "#3a3a3a",
        "toolbar_bg": "#2a2a2a",
        "menu_bg": "#2a2a2a",
        "statusbar_bg": "#1a1a1a",
        "tab_bg": "#2a2a2a",
        "tab_selected": "#202020",
        "button_bg": "#3a3a3a",
        "button_fg": "#e0e0e0",
        "gradient": True,
        "gradient_start": "#202020",
        "gradient_end": "#2a2a2a",
        "accent": "#90caf9",
        "description": "简约的太空灰主题，适合专注编程和设计工作",
    },
}


class ThemeManager:
    """主题管理器"""

    def __init__(self):
        self.current_theme = "light"
        self.themes = THEMES
        # 加载自定义主题
        self.load_custom_themes()

    def load_custom_themes(self):
        """从配置文件加载自定义主题"""
        try:
            from config_manager import config_manager
            # 读取配置文件中的自定义主题
            custom_themes = config_manager.get("custom_themes", {})
            if custom_themes:
                self.themes.update(custom_themes)
        except Exception as e:
            print(f"加载自定义主题失败: {e}")

    def save_custom_themes(self):
        """保存自定义主题到配置文件"""
        try:
            from config_manager import config_manager
            # 只保存自定义主题（非默认主题）
            default_theme_keys = set(THEMES.keys())
            custom_themes = {k: v for k, v in self.themes.items() if k not in default_theme_keys}
            config_manager.set("custom_themes", custom_themes)
            config_manager.save()
        except Exception as e:
            print(f"保存自定义主题失败: {e}")

    def get_theme(self, theme_name=None):
        """获取主题配置"""
        if theme_name is None:
            theme_name = self.current_theme
        return self.themes.get(theme_name, self.themes["light"])

    def set_theme(self, theme_name):
        """设置当前主题"""
        if theme_name in self.themes:
            self.current_theme = theme_name
            return True
        return False

    def get_theme_names(self):
        """获取所有主题名称"""
        return list(self.themes.keys())

    def get_theme_display_name(self, theme_name):
        """获取主题显示名称"""
        theme = self.themes.get(theme_name)
        if theme:
            return theme["name"]
        return theme_name

    def is_dark_theme(self, theme_name=None):
        """判断是否为深色主题"""
        theme = self.get_theme(theme_name)
        return theme.get("type") == "dark"

    def generate_random_theme(self):
        """生成随机主题"""
        # 随机选择主题类型
        theme_type = random.choice(["light", "dark"])
        
        # 生成随机颜色
        def generate_color(base, variation):
            """生成基于基础值的随机颜色"""
            r = max(0, min(255, base[0] + random.randint(-variation, variation)))
            g = max(0, min(255, base[1] + random.randint(-variation, variation)))
            b = max(0, min(255, base[2] + random.randint(-variation, variation)))
            return f"#{r:02x}{g:02x}{b:02x}"
        
        # 根据主题类型设置基础颜色
        if theme_type == "light":
            # 亮主题基础颜色，不要太亮
            base_bg = (240, 240, 240)  # 浅灰色
            base_fg = (50, 50, 50)     # 深灰色
        else:
            # 暗主题基础颜色，不要太暗
            base_bg = (40, 40, 60)      # 深灰色带点蓝
            base_fg = (200, 200, 200)   # 浅灰色
        
        # 生成主色调
        accent_hue = random.randint(0, 360)
        accent_r, accent_g, accent_b = self.hsv_to_rgb(accent_hue, 0.7, 0.8)
        accent_color = f"#{accent_r:02x}{accent_g:02x}{accent_b:02x}"
        
        # 生成主题颜色
        editor_bg = generate_color(base_bg, 10)
        editor_fg = generate_color(base_fg, 20)
        editor_line = generate_color(base_bg, 20)
        editor_selection = generate_color((100, 150, 255), 30) if theme_type == "light" else generate_color((50, 100, 200), 30)
        preview_bg = editor_bg
        preview_fg = editor_fg
        preview_link = accent_color
        preview_code_bg = generate_color(base_bg, 30)
        preview_border = generate_color(base_bg, 40)
        toolbar_bg = generate_color(base_bg, 15)
        menu_bg = toolbar_bg
        statusbar_bg = generate_color(base_bg, 25)
        tab_bg = generate_color(base_bg, 20)
        tab_selected = editor_bg
        button_bg = generate_color(base_bg, 30)
        button_fg = editor_fg
        
        # 生成渐变颜色
        gradient_start = generate_color(base_bg, 5)
        gradient_end = generate_color(base_bg, 25)
        
        # 随机字体设置
        font_families = ["Microsoft YaHei", "Segoe UI", "Arial", "Georgia", "Consolas", "Courier New", "Trebuchet MS"]
        font_family = random.choice(font_families)
        font_size = random.randint(10, 14)
        font_weights = ["normal", "400", "500", "600", "700"]
        font_weight = random.choice(font_weights)
        
        # 生成主题名称
        light_names = ["清新", "明亮", "活力", "阳光", "轻盈", "纯净", "温暖", "柔和"]
        dark_names = ["深邃", "神秘", "优雅", "沉稳", "宁静", "专业", "现代", "科技"]
        colors = ["蓝", "绿", "橙", "粉", "紫", "金", "灰", "青"]
        if theme_type == "light":
            name = f"{random.choice(light_names)}{random.choice(colors)}"
        else:
            name = f"{random.choice(dark_names)}{random.choice(colors)}"
        
        # 生成主题描述
        light_descriptions = ["清新明亮的主题，适合长时间阅读", "活力四射的主题，带来积极的工作氛围", "温暖柔和的主题，营造舒适的编辑环境"]
        dark_descriptions = ["深邃神秘的主题，适合夜间使用", "专业沉稳的主题，提升工作效率", "现代科技感的主题，激发创意灵感"]
        description = random.choice(light_descriptions if theme_type == "light" else dark_descriptions)
        
        # 生成主题ID
        theme_id = f"random_{random.randint(1000, 9999)}"
        
        # 创建主题
        random_theme = {
            "name": name,
            "type": theme_type,
            "font_family": font_family,
            "font_size": font_size,
            "font_weight": font_weight,
            "editor_bg": editor_bg,
            "editor_fg": editor_fg,
            "editor_line": editor_line,
            "editor_selection": editor_selection,
            "preview_bg": preview_bg,
            "preview_fg": preview_fg,
            "preview_link": preview_link,
            "preview_code_bg": preview_code_bg,
            "preview_border": preview_border,
            "toolbar_bg": toolbar_bg,
            "menu_bg": menu_bg,
            "statusbar_bg": statusbar_bg,
            "tab_bg": tab_bg,
            "tab_selected": tab_selected,
            "button_bg": button_bg,
            "button_fg": button_fg,
            "gradient": True,
            "gradient_start": gradient_start,
            "gradient_end": gradient_end,
            "accent": accent_color,
            "description": description,
        }
        
        # 添加到主题列表
        self.themes[theme_id] = random_theme
        return theme_id

    def hsv_to_rgb(self, h, s, v):
        """将HSV颜色转换为RGB"""
        import colorsys
        r, g, b = colorsys.hsv_to_rgb(h/360, s, v)
        return int(r*255), int(g*255), int(b*255)

    def get_editor_stylesheet(self, theme_name=None):
        """获取编辑器样式表"""
        theme = self.get_theme(theme_name)

        return f"""
            QTextEdit {{
                background-color: {theme["editor_bg"]};
                color: {theme["editor_fg"]};
                selection-background-color: {theme["editor_selection"]};
            }}
        """

    def get_main_window_stylesheet(self, theme_name=None):
        """获取主窗口样式表"""
        theme = self.get_theme(theme_name)

        is_dark = theme.get("type") == "dark"
        if is_dark:
            menubar_bg = theme["menu_bg"]
            menubar_fg = theme["editor_fg"]
            menubar_border = theme["preview_border"]
        else:
            menubar_bg = "#e8e8e8"
            menubar_fg = "#333333"
            menubar_border = "#cccccc"

        # 获取字体设置
        font_family = theme.get('font_family', 'Microsoft YaHei')
        font_size = theme.get('font_size', 12)
        font_weight = theme.get('font_weight', 'normal')

        return f"""
            QMainWindow {{
                background-color: {theme["editor_bg"]};
                font-family: {font_family};
                font-size: {font_size}px;
                font-weight: {font_weight};
            }}
            QToolBar {{
                background-color: {theme["toolbar_bg"]};
                border: none;
                padding: 4px;
                font-family: {font_family};
                font-size: {font_size}px;
                font-weight: {font_weight};
            }}
            QMenuBar {{
                background-color: {menubar_bg};
                color: {menubar_fg};
                border-bottom: 1px solid {menubar_border};
                font-family: {font_family};
                font-size: {font_size}px;
                font-weight: {font_weight};
            }}
            QMenuBar::item {{
                background-color: transparent;
                padding: 6px 12px;
                font-family: {font_family};
                font-size: {font_size}px;
                font-weight: {font_weight};
            }}
            QMenuBar::item:selected {{
                background-color: {theme["editor_selection"]};
            }}
            QMenuBar::item:active {{
                background-color: {theme["editor_selection"]};
            }}
            QMenu {{
                background-color: {menubar_bg};
                color: {menubar_fg};
                border: 1px solid {menubar_border};
                font-family: {font_family};
                font-size: {font_size}px;
                font-weight: {font_weight};
            }}
            QMenu::item {{
                padding: 6px 24px;
                font-family: {font_family};
                font-size: {font_size}px;
                font-weight: {font_weight};
            }}
            QMenu::item:selected {{
                background-color: {theme["editor_selection"]};
            }}
            QStatusBar {{
                background-color: {theme["statusbar_bg"]};
                color: {theme["editor_fg"]};
                font-family: {font_family};
                font-size: {font_size}px;
                font-weight: {font_weight};
            }}
            QTabWidget::pane {{
                border: 1px solid {theme["preview_border"]};
                background-color: {theme["editor_bg"]};
            }}
            QTabBar::tab {{
                background-color: {theme["tab_bg"]};
                color: {theme["editor_fg"]};
                padding: 6px 12px;
                border: 1px solid {theme["preview_border"]};
                border-bottom: none;
                font-family: {font_family};
                font-size: {font_size}px;
                font-weight: {font_weight};
            }}
            QTabBar::tab:selected {{
                background-color: {theme["tab_selected"]};
            }}
            QTabBar::tab:hover {{
                background-color: {theme["editor_selection"]};
            }}
            QToolButton {{
                background-color: transparent;
                border: none;
                padding: 6px 12px;
                color: {theme["editor_fg"]};
                font-family: {font_family};
                font-size: {font_size}px;
                font-weight: {font_weight};
                border-radius: 4px;
            }}
            QToolButton:hover {{
                background-color: {theme["editor_selection"]};
            }}
            QToolButton:checked {{
                background-color: {theme["preview_link"]};
                color: white;
            }}
            QToolButton:checked:hover {{
                background-color: {theme["preview_link"]};
                opacity: 0.8;
            }}
            QComboBox {{
                background-color: {theme["editor_bg"]};
                color: {theme["editor_fg"]};
                border: 1px solid {theme["preview_border"]};
                padding: 4px;
                border-radius: 4px;
            }}
            QComboBox::drop-down {{
                border: none;
            }}
            QComboBox QAbstractItemView {{
                background-color: {theme["menu_bg"]};
                color: {theme["editor_fg"]};
                selection-background-color: {theme["editor_selection"]};
            }}
            QScrollBar:vertical {{
                background: {theme["editor_bg"]};
                width: 10px;
            }}
            QScrollBar::handle:vertical {{
                background: {theme["preview_border"]};
                min-height: 20px;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
            QScrollBar:horizontal {{
                background: {theme["editor_bg"]};
                height: 10px;
            }}
            QScrollBar::handle:horizontal {{
                background: {theme["preview_border"]};
                min-width: 20px;
            }}
            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
                width: 0px;
            }}
        """

    def get_palette(self, theme_name=None):
        """获取调色板"""
        theme = self.get_theme(theme_name)

        if theme["type"] == "dark":
            palette = QPalette()
            palette.setColor(QPalette.ColorRole.Window, QColor(theme["editor_bg"]))
            palette.setColor(QPalette.ColorRole.WindowText, QColor(theme["editor_fg"]))
            palette.setColor(QPalette.ColorRole.Base, QColor(theme["editor_bg"]))
            palette.setColor(
                QPalette.ColorRole.AlternateBase, QColor(theme["editor_line"])
            )
            palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(theme["editor_bg"]))
            palette.setColor(QPalette.ColorRole.ToolTipText, QColor(theme["editor_fg"]))
            palette.setColor(QPalette.ColorRole.Text, QColor(theme["editor_fg"]))
            palette.setColor(QPalette.ColorRole.Button, QColor(theme["toolbar_bg"]))
            palette.setColor(QPalette.ColorRole.ButtonText, QColor(theme["editor_fg"]))
            palette.setColor(QPalette.ColorRole.BrightText, QColor("#ff0000"))
            palette.setColor(QPalette.ColorRole.Link, QColor(theme["preview_link"]))
            palette.setColor(
                QPalette.ColorRole.Highlight, QColor(theme["editor_selection"])
            )
            palette.setColor(
                QPalette.ColorRole.HighlightedText, QColor(theme["editor_fg"])
            )
            return palette
        else:
            return QPalette()

    def get_webview_stylesheet(self, theme_name=None):
        """获取WebView样式表（用于Markdown渲染）"""
        theme = self.get_theme(theme_name)

        # 获取字体设置
        font_family = theme.get('font_family', 'Microsoft YaHei')
        font_size = theme.get('font_size', 12)
        font_weight = theme.get('font_weight', 'normal')

        # 计算层次感颜色
        def adjust_color(color, factor):
            """调整颜色亮度"""
            import re
            match = re.match(r'^#([0-9a-fA-F]{2})([0-9a-fA-F]{2})([0-9a-fA-F]{2})$', color)
            if match:
                r = int(match.group(1), 16)
                g = int(match.group(2), 16)
                b = int(match.group(3), 16)
                r = min(255, max(0, int(r * factor)))
                g = min(255, max(0, int(g * factor)))
                b = min(255, max(0, int(b * factor)))
                return f'#{r:02x}{g:02x}{b:02x}'
            return color

        # 生成层次感颜色
        fg_dark = adjust_color(theme["preview_fg"], 0.7)
        fg_light = adjust_color(theme["preview_fg"], 1.2)
        border_light = adjust_color(theme["preview_border"], 1.2)
        border_dark = adjust_color(theme["preview_border"], 0.8)
        code_bg_light = adjust_color(theme["preview_code_bg"], 1.1)
        code_bg_dark = adjust_color(theme["preview_code_bg"], 0.9)

        return f"""
            body {{
                font-family: "{font_family}", "Segoe UI", Arial, sans-serif;
                font-size: {font_size + 2}px;
                font-weight: {font_weight};
                line-height: 1.6;
                color: {theme["preview_fg"]};
                background-color: {theme["preview_bg"]};
                padding: 20px;
                margin: 0;
                background-image: linear-gradient(135deg, {theme["preview_bg"]} 0%, {adjust_color(theme["preview_bg"], 1.02)} 100%);
            }}
            a {{
                color: {theme["preview_link"]};
                text-decoration: none;
                transition: all 0.3s ease;
            }}
            a:hover {{
                text-decoration: underline;
                color: {adjust_color(theme["preview_link"], 1.2)};
            }}
            h1, h2, h3, h4, h5, h6 {{
                color: {fg_light};
                margin-top: 24px;
                margin-bottom: 16px;
                font-weight: 600;
                line-height: 1.25;
                text-shadow: 0 1px 2px rgba(0, 0, 0, 0.1);
            }}
            h1 {{ 
                font-size: 2em; 
                border-bottom: 2px solid {border_light}; 
                padding-bottom: 0.3em;
                margin-top: 0;
            }}
            h2 {{ 
                font-size: 1.5em; 
                border-bottom: 1px solid {border_dark}; 
                padding-bottom: 0.3em;
            }}
            h3 {{ 
                font-size: 1.25em; 
                color: {theme["preview_link"]};
            }}
            h4 {{ font-size: 1em; }}
            h5 {{ font-size: 0.875em; }}
            h6 {{ font-size: 0.85em; color: {fg_dark}; }}
            code {{
                font-family: "Consolas", "Courier New", monospace;
                font-size: 13px;
                background-color: {code_bg_light};
                padding: 0.2em 0.4em;
                border-radius: 3px;
                border: 1px solid {border_dark};
            }}
            pre {{
                background-color: {code_bg_dark};
                padding: 16px;
                overflow: auto;
                border-radius: 6px;
                line-height: 1.45;
                border: 1px solid {border_light};
                box-shadow: inset 0 1px 3px rgba(0, 0, 0, 0.1);
            }}
            pre code {{
                background-color: transparent;
                padding: 0;
                border: none;
            }}
            blockquote {{
                margin: 16px 0;
                padding: 12px 20px;
                color: {fg_dark};
                border-left: 4px solid {theme["preview_link"]};
                background-color: {adjust_color(theme["preview_bg"], 0.98)};
                border-radius: 0 4px 4px 0;
                box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
            }}
            ul, ol {{
                padding-left: 2em;
                margin: 16px 0;
            }}
            li {{
                margin-bottom: 8px;
                position: relative;
            }}
            ul li {{ 
                list-style-type: disc;
            }}
            ul ul li {{ 
                list-style-type: circle;
            }}
            ol li {{ 
                list-style-type: decimal;
            }}
            table {{
                border-collapse: collapse;
                width: 100%;
                margin: 16px 0;
                box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
                border-radius: 4px;
                overflow: hidden;
            }}
            th, td {{
                border: 1px solid {border_dark};
                padding: 10px 14px;
                text-align: left;
            }}
            th {{
                background-color: {code_bg_light};
                font-weight: 600;
                color: {fg_light};
                border-bottom: 2px solid {theme["preview_link"]};
            }}
            tr:nth-child(even) {{
                background-color: {adjust_color(theme["preview_bg"], 0.98)};
            }}
            tr:hover {{
                background-color: {adjust_color(theme["preview_bg"], 0.96)};
            }}
            hr {{
                height: 1px;
                background: linear-gradient(to right, transparent, {border_light}, transparent);
                border: none;
                margin: 24px 0;
            }}
            img {{
                max-width: 100%;
                height: auto;
                cursor: pointer;
                border-radius: 4px;
                box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
                transition: all 0.3s ease;
            }}
            img:hover {{
                transform: translateY(-2px);
                box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
            }}
            .image-viewer {{
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background-color: rgba(0, 0, 0, 0.9);
                display: none;
                justify-content: center;
                align-items: center;
                z-index: 9999;
                backdrop-filter: blur(5px);
            }}
            .image-viewer.active {{
                display: flex;
            }}
            .image-viewer img {{
                max-width: 90%;
                max-height: 90%;
                cursor: move;
                box-shadow: 0 0 20px rgba(255, 255, 255, 0.3);
            }}
            .image-viewer .close-btn {{
                position: absolute;
                top: 20px;
                right: 20px;
                color: white;
                font-size: 30px;
                cursor: pointer;
                background-color: rgba(255, 255, 255, 0.1);
                width: 40px;
                height: 40px;
                border-radius: 50%;
                display: flex;
                align-items: center;
                justify-content: center;
                transition: all 0.3s ease;
            }}
            .image-viewer .close-btn:hover {{
                background-color: rgba(255, 255, 255, 0.2);
                transform: scale(1.1);
            }}
            .image-viewer .toolbar {{
                position: absolute;
                bottom: 20px;
                display: flex;
                gap: 10px;
                background-color: rgba(0, 0, 0, 0.5);
                padding: 10px;
                border-radius: 8px;
                backdrop-filter: blur(10px);
            }}
            .image-viewer .toolbar button {{
                background-color: rgba(255, 255, 255, 0.2);
                color: white;
                border: 1px solid rgba(255, 255, 255, 0.3);
                padding: 8px 16px;
                cursor: pointer;
                border-radius: 4px;
                transition: all 0.3s ease;
            }}
            .image-viewer .toolbar button:hover {{
                background-color: rgba(255, 255, 255, 0.3);
                transform: translateY(-2px);
            }}
            .copy-btn {{
                position: absolute;
                top: 8px;
                right: 8px;
                background-color: {theme["preview_link"]};
                color: white;
                border: none;
                padding: 4px 12px;
                border-radius: 4px;
                cursor: pointer;
                font-size: 12px;
                opacity: 0;
                transition: all 0.3s ease;
                box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
            }}
            pre:hover .copy-btn {{
                opacity: 1;
                transform: translateY(-2px);
            }}
            .copy-btn:hover {{
                opacity: 0.8;
                background-color: {adjust_color(theme["preview_link"], 1.1)};
            }}
            .current-line-highlight {{
                background-color: {theme["editor_selection"]};
                transition: background-color 0.3s;
                border-left: 3px solid {theme["preview_link"]};
            }}
            /* 代码块语法高亮增强 */
            .highlight {{ 
                background-color: {code_bg_dark};
                border-radius: 6px;
                overflow: auto;
            }}
            .highlight pre {{ 
                margin: 0;
                border: none;
                box-shadow: none;
            }}
            /* 响应式设计 */
            @media (max-width: 768px) {{
                body {{
                    padding: 10px;
                }}
                h1 {{ font-size: 1.8em; }}
                h2 {{ font-size: 1.4em; }}
                h3 {{ font-size: 1.2em; }}
            }}
        """


theme_manager = ThemeManager()
