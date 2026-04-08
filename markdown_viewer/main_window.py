#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
主窗口模块
"""

import os
import sys
import requests
from PyQt6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QToolBar,
    QStatusBar,
    QMenuBar,
    QMenu,
    QLabel,
    QFileDialog,
    QDialog,
    QMessageBox,
    QSplitter,
    QDockWidget,
    QTreeWidget,
    QTreeWidgetItem,
    QTextEdit,
    QLineEdit,
    QPushButton,
    QHBoxLayout as QHDialogLayout,
    QComboBox,
    QApplication,
    QGroupBox,
    QGridLayout,
    QSpinBox,
    QCheckBox
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QThread
from PyQt6.QtGui import QAction, QKeySequence, QIcon, QColor

from markdown_tab import MarkdownTabWidget
from theme_manager import theme_manager
from config_manager import config_manager
from utils import DEFAULT_THEME, is_markdown_file, get_file_name



class FindReplaceDialog(QDialog):
    """查找替换对话框"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.init_ui()

    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle("查找和替换")
        self.setMinimumWidth(400)

        layout = QVBoxLayout(self)

        find_layout = QHDialogLayout()
        self.find_label = QLabel("查找:")
        self.find_input = QLineEdit()
        self.find_input.returnPressed.connect(self.find_next)
        # 添加文本变化信号连接，实时刷新查找结果
        self.find_input.textChanged.connect(self.on_find_text_changed)
        find_layout.addWidget(self.find_label)
        find_layout.addWidget(self.find_input)
        layout.addLayout(find_layout)

        replace_layout = QHDialogLayout()
        self.replace_label = QLabel("替换为:")
        self.replace_input = QLineEdit()
        replace_layout.addWidget(self.replace_label)
        replace_layout.addWidget(self.replace_input)
        layout.addLayout(replace_layout)

        options_layout = QHDialogLayout()
        self.case_checkbox = QComboBox()
        self.case_checkbox.addItems(["区分大小写", "不区分大小写"])
        options_layout.addWidget(QLabel("选项:"))
        options_layout.addWidget(self.case_checkbox)
        layout.addLayout(options_layout)

        button_layout = QHDialogLayout()
        self.find_prev_btn = QPushButton("查找上一个")
        self.find_prev_btn.clicked.connect(self.find_previous)
        self.find_btn = QPushButton("查找下一个")
        self.find_btn.clicked.connect(self.find_next)
        self.replace_btn = QPushButton("替换")
        self.replace_btn.clicked.connect(self.replace)
        self.replace_all_btn = QPushButton("替换全部")
        self.replace_all_btn.clicked.connect(self.replace_all)
        self.close_btn = QPushButton("关闭")
        self.close_btn.clicked.connect(self.close)

        button_layout.addWidget(self.find_prev_btn)
        button_layout.addWidget(self.find_btn)
        button_layout.addWidget(self.replace_btn)
        button_layout.addWidget(self.replace_all_btn)
        button_layout.addWidget(self.close_btn)
        layout.addLayout(button_layout)

    def find_next(self):
        """查找下一个"""
        try:
            tab = self.parent_window.tab_widget.get_current_tab()
            if not tab:
                return

            find_text = self.find_input.text()
            if not find_text:
                return

            case_sensitive = self.case_checkbox.currentIndex() == 0

            # 只在编辑窗口中查找
            tab.editor.find_text(find_text, case_sensitive=case_sensitive, forward=True)
        except Exception as e:
            print(f"查找功能错误: {e}")
    
    def find_previous(self):
        """查找上一个"""
        try:
            tab = self.parent_window.tab_widget.get_current_tab()
            if not tab:
                return

            find_text = self.find_input.text()
            if not find_text:
                return

            case_sensitive = self.case_checkbox.currentIndex() == 0

            # 只在编辑窗口中查找
            tab.editor.find_text(find_text, case_sensitive=case_sensitive, forward=False)
        except Exception as e:
            print(f"查找功能错误: {e}")
    
    def on_find_text_changed(self):
        """查找文本变化时的处理函数"""
        try:
            # 当用户输入新的查找词时，执行一次查找
            self.find_next()
        except Exception as e:
            print(f"查找文本变化处理错误: {e}")

    def replace(self):
        """替换"""
        try:
            tab = self.parent_window.tab_widget.get_current_tab()
            if not tab:
                return

            find_text = self.find_input.text()
            replace_text = self.replace_input.text()
            case_sensitive = self.case_checkbox.currentIndex() == 0

            tab.editor.replace_text(find_text, replace_text, case_sensitive=case_sensitive)
        except Exception as e:
            print(f"替换功能错误: {e}")

    def replace_all(self):
        """替换全部"""
        try:
            tab = self.parent_window.tab_widget.get_current_tab()
            if not tab:
                return

            find_text = self.find_input.text()
            replace_text = self.replace_input.text()
            case_sensitive = self.case_checkbox.currentIndex() == 0

            count = tab.editor.replace_all(
                find_text, replace_text, case_sensitive=case_sensitive
            )

            QMessageBox.information(self, "替换完成", f"已完成 {count} 处替换")
        except Exception as e:
            print(f"替换全部功能错误: {e}")


class CustomThemeDialog(QDialog):
    """自定义主题对话框"""

    def __init__(self, parent=None, theme_name=None):
        super().__init__(parent)
        self.parent_window = parent
        # 如果提供了主题名称，使用它；否则使用父窗口的当前主题
        if theme_name:
            self.theme_name = theme_name
        elif self.parent_window:
            self.theme_name = self.parent_window.theme
        else:
            self.theme_name = "custom"
        try:
            # 读取当前主题样式
            current_theme = theme_manager.get_theme(self.theme_name)
            if current_theme:
                self.theme = current_theme.copy()
            else:
                # 如果当前主题不存在，使用浅色主题
                light_theme = theme_manager.get_theme("light")
                if light_theme:
                    self.theme = light_theme.copy()
                else:
                    # 创建一个默认主题
                    self.theme = {
                        "name": "自定义主题",
                        "type": "light",
                        "font_family": "Microsoft YaHei",
                        "font_size": 12,
                        "font_weight": "normal",
                        "editor_bg": "#ffffff",
                        "editor_fg": "#333333",
                        "editor_line": "#f0f0f0",
                        "editor_selection": "#cce8ff",
                        "preview_bg": "#ffffff",
                        "preview_fg": "#333333",
                        "preview_link": "#0066cc",
                        "preview_code_bg": "#f5f5f5",
                        "preview_border": "#e0e0e0",
                        "toolbar_bg": "#f8f8f8",
                        "menu_bg": "#f8f8f8",
                        "statusbar_bg": "#f0f0f0",
                        "tab_bg": "#e8e8e8",
                        "tab_selected": "#ffffff",
                        "button_bg": "#e0e0e0",
                        "button_fg": "#333333",
                        "gradient": False,
                        "accent": "#0066cc",
                        "description": "用户自定义主题"
                    }
        except Exception as e:
            print(f"初始化主题失败: {e}")
            # 创建一个安全的默认主题
            self.theme = {
                "name": "自定义主题",
                "type": "light",
                "font_family": "Microsoft YaHei",
                "font_size": 12,
                "font_weight": "normal",
                "editor_bg": "#ffffff",
                "editor_fg": "#333333",
                "editor_line": "#f0f0f0",
                "editor_selection": "#cce8ff",
                "preview_bg": "#ffffff",
                "preview_fg": "#333333",
                "preview_link": "#0066cc",
                "preview_code_bg": "#f5f5f5",
                "preview_border": "#e0e0e0",
                "toolbar_bg": "#f8f8f8",
                "menu_bg": "#f8f8f8",
                "statusbar_bg": "#f0f0f0",
                "tab_bg": "#e8e8e8",
                "tab_selected": "#ffffff",
                "button_bg": "#e0e0e0",
                "button_fg": "#333333",
                "gradient": False,
                "accent": "#0066cc",
                "description": "用户自定义主题"
            }
        self.init_ui()

    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle("自定义主题")
        self.setMinimumWidth(700)
        self.setMinimumHeight(500)

        layout = QVBoxLayout(self)

        # 主题选择区域
        theme_group = QGroupBox("主题选择")
        theme_layout = QHBoxLayout(theme_group)
        theme_layout.addWidget(QLabel("选择主题:"))
        self.theme_list = QComboBox()
        # 加载所有主题
        self.load_theme_list()
        # 设置当前主题为默认选择
        if self.theme_name in theme_manager.get_theme_names():
            self.theme_list.setCurrentText(theme_manager.get_theme_display_name(self.theme_name))
        # 连接主题选择信号
        self.theme_list.currentIndexChanged.connect(self.on_theme_selected)
        theme_layout.addWidget(self.theme_list)
        layout.addWidget(theme_group)

        # 颜色设置区域
        color_group = QGroupBox("颜色设置")
        color_layout = QGridLayout(color_group)

        # 编辑器背景色
        color_layout.addWidget(QLabel("编辑器背景:"), 0, 0)
        self.editor_bg = QPushButton(self.theme.get("editor_bg", "#ffffff"))
        self.editor_bg.setStyleSheet(f"background-color: {self.theme.get('editor_bg', '#ffffff')};")
        self.editor_bg.clicked.connect(lambda: self.select_color("editor_bg", self.editor_bg))
        color_layout.addWidget(self.editor_bg, 0, 1)

        # 编辑器文本色
        color_layout.addWidget(QLabel("编辑器文本:"), 1, 0)
        self.editor_fg = QPushButton(self.theme.get("editor_fg", "#333333"))
        self.editor_fg.setStyleSheet(f"background-color: {self.theme.get('editor_fg', '#333333')};")
        self.editor_fg.clicked.connect(lambda: self.select_color("editor_fg", self.editor_fg))
        color_layout.addWidget(self.editor_fg, 1, 1)

        # 预览背景色
        color_layout.addWidget(QLabel("预览背景:"), 2, 0)
        self.preview_bg = QPushButton(self.theme.get("preview_bg", "#ffffff"))
        self.preview_bg.setStyleSheet(f"background-color: {self.theme.get('preview_bg', '#ffffff')};")
        self.preview_bg.clicked.connect(lambda: self.select_color("preview_bg", self.preview_bg))
        color_layout.addWidget(self.preview_bg, 2, 1)

        # 预览文本色
        color_layout.addWidget(QLabel("预览文本:"), 3, 0)
        self.preview_fg = QPushButton(self.theme.get("preview_fg", "#333333"))
        self.preview_fg.setStyleSheet(f"background-color: {self.theme.get('preview_fg', '#333333')};")
        self.preview_fg.clicked.connect(lambda: self.select_color("preview_fg", self.preview_fg))
        color_layout.addWidget(self.preview_fg, 3, 1)

        # 链接颜色
        color_layout.addWidget(QLabel("链接颜色:"), 4, 0)
        self.preview_link = QPushButton(self.theme.get("preview_link", "#0066cc"))
        self.preview_link.setStyleSheet(f"background-color: {self.theme.get('preview_link', '#0066cc')};")
        self.preview_link.clicked.connect(lambda: self.select_color("preview_link", self.preview_link))
        color_layout.addWidget(self.preview_link, 4, 1)

        # 工具栏背景色
        color_layout.addWidget(QLabel("工具栏背景:"), 5, 0)
        self.toolbar_bg = QPushButton(self.theme.get("toolbar_bg", "#f8f8f8"))
        self.toolbar_bg.setStyleSheet(f"background-color: {self.theme.get('toolbar_bg', '#f8f8f8')};")
        self.toolbar_bg.clicked.connect(lambda: self.select_color("toolbar_bg", self.toolbar_bg))
        color_layout.addWidget(self.toolbar_bg, 5, 1)

        # 状态栏背景色
        color_layout.addWidget(QLabel("状态栏背景:"), 6, 0)
        self.statusbar_bg = QPushButton(self.theme.get("statusbar_bg", "#f0f0f0"))
        self.statusbar_bg.setStyleSheet(f"background-color: {self.theme.get('statusbar_bg', '#f0f0f0')};")
        self.statusbar_bg.clicked.connect(lambda: self.select_color("statusbar_bg", self.statusbar_bg))
        color_layout.addWidget(self.statusbar_bg, 6, 1)

        layout.addWidget(color_group)

        # 字体设置区域
        font_group = QGroupBox("字体设置")
        font_layout = QVBoxLayout(font_group)

        font_row = QHBoxLayout()
        font_row.addWidget(QLabel("字体家族:"))
        self.font_family = QComboBox()
        # 增加更多Windows字体选项
        # 中文字体
        chinese_fonts = [
            "Microsoft YaHei", "SimSun", "SimHei", "FangSong", "KaiTi", "Microsoft YaHei UI",
            "Microsoft JhengHei", "PingFang SC", "Heiti TC", "WenQuanYi Micro Hei", "Source Han Sans"
        ]
        # 英文字体
        english_fonts = [
            "Consolas", "Segoe UI", "Arial", "Georgia", "Courier New", "Trebuchet MS",
            "Calibri", "Cambria", "Times New Roman", "Verdana", "Tahoma", "Impact", "Comic Sans MS",
            "Arial Black", "Lucida Console", "Garamond", "Book Antiqua", "Century Gothic"
        ]
        # 合并字体列表，中文字体在前
        font_families = chinese_fonts + english_fonts
        self.font_family.addItems(font_families)
        current_font = self.theme.get("font_family", "Microsoft YaHei")
        if current_font in font_families:
            self.font_family.setCurrentText(current_font)
        else:
            # 如果当前字体不在列表中，使用默认字体
            self.font_family.setCurrentText("Microsoft YaHei")
        # 添加实时保存信号
        self.font_family.currentTextChanged.connect(self.on_setting_changed)
        font_row.addWidget(self.font_family)
        font_layout.addLayout(font_row)

        font_size_row = QHBoxLayout()
        font_size_row.addWidget(QLabel("字体大小:"))
        self.font_size = QSpinBox()
        self.font_size.setMinimum(8)
        self.font_size.setMaximum(24)
        self.font_size.setValue(self.theme.get("font_size", 12))
        # 添加实时保存信号
        self.font_size.valueChanged.connect(self.on_setting_changed)
        font_size_row.addWidget(self.font_size)
        font_layout.addLayout(font_size_row)

        font_weight_row = QHBoxLayout()
        font_weight_row.addWidget(QLabel("字体权重:"))
        self.font_weight = QComboBox()
        self.font_weight.addItems(["normal", "400", "500", "600", "700"])
        current_weight = self.theme.get("font_weight", "normal")
        if current_weight in ["normal", "400", "500", "600", "700"]:
            self.font_weight.setCurrentText(current_weight)
        # 添加实时保存信号
        self.font_weight.currentTextChanged.connect(self.on_setting_changed)
        font_weight_row.addWidget(self.font_weight)
        font_layout.addLayout(font_weight_row)

        layout.addWidget(font_group)

        # 主题类型
        type_row = QHBoxLayout()
        type_row.addWidget(QLabel("主题类型:"))
        self.theme_type = QComboBox()
        self.theme_type.addItems(["light", "dark"])
        current_type = self.theme.get("type", "light")
        if current_type in ["light", "dark"]:
            self.theme_type.setCurrentText(current_type)
        # 添加实时保存信号
        self.theme_type.currentTextChanged.connect(self.on_setting_changed)
        type_row.addWidget(self.theme_type)
        layout.addLayout(type_row)

        # 渐变设置
        gradient_row = QHBoxLayout()
        gradient_row.addWidget(QLabel("启用渐变:"))
        self.gradient = QCheckBox()
        self.gradient.setChecked(self.theme.get("gradient", False))
        # 添加实时保存信号
        self.gradient.stateChanged.connect(self.on_setting_changed)
        gradient_row.addWidget(self.gradient)
        layout.addLayout(gradient_row)



        # 按钮区域
        button_layout = QHBoxLayout()
        self.reset_btn = QPushButton("恢复默认")
        self.reset_btn.clicked.connect(self.reset_to_default)
        self.apply_btn = QPushButton("应用主题")
        self.apply_btn.clicked.connect(self.apply_theme)
        self.save_btn = QPushButton("保存主题")
        self.save_btn.clicked.connect(self.save_theme)
        self.delete_btn = QPushButton("删除主题")
        self.delete_btn.clicked.connect(self.delete_theme)
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.clicked.connect(self.close)
        button_layout.addWidget(self.reset_btn)
        button_layout.addWidget(self.apply_btn)
        button_layout.addWidget(self.save_btn)
        button_layout.addWidget(self.delete_btn)
        button_layout.addWidget(self.cancel_btn)
        layout.addLayout(button_layout)

    def select_color(self, color_key, button):
        """选择颜色"""
        from PyQt6.QtWidgets import QColorDialog
        current_color = self.theme.get(color_key, "#ffffff")
        color = QColorDialog.getColor(QColor(current_color), self, f"选择{color_key}颜色")
        if color.isValid():
            color_hex = color.name()
            self.theme[color_key] = color_hex
            button.setStyleSheet(f"background-color: {color_hex};")

    def save_theme(self):
        """保存主题"""
        try:
            # 更新主题设置
            self.theme["font_family"] = self.font_family.currentText()
            self.theme["font_size"] = self.font_size.value()
            self.theme["font_weight"] = self.font_weight.currentText()
            self.theme["type"] = self.theme_type.currentText()
            self.theme["gradient"] = self.gradient.isChecked()
            
            # 生成主题名称：原主题名+修改
            base_theme_name = self.theme_name
            if not base_theme_name.endswith("修改"):
                new_theme_name = base_theme_name + "修改"
            else:
                new_theme_name = base_theme_name
            
            # 不需要确保主题名称唯一，直接覆盖已存在的主题
            # 更新主题信息
            self.theme["name"] = new_theme_name
            self.theme["description"] = f"基于{base_theme_name}的修改主题"
            
            # 确保所有必要的颜色值都存在
            required_colors = [
                "editor_bg", "editor_fg", "editor_line", "editor_selection",
                "preview_bg", "preview_fg", "preview_link", "preview_code_bg", "preview_border",
                "toolbar_bg", "menu_bg", "statusbar_bg", "tab_bg", "tab_selected",
                "button_bg", "button_fg"
            ]
            for color_key in required_colors:
                if color_key not in self.theme:
                    # 如果颜色不存在，设置默认值
                    if self.theme.get("type") == "dark":
                        self.theme[color_key] = "#333333" if "bg" in color_key else "#ffffff"
                    else:
                        self.theme[color_key] = "#ffffff" if "bg" in color_key else "#333333"
            
            # 保存到主题管理器（直接覆盖）
            theme_manager.themes[new_theme_name] = self.theme
            
            # 保存自定义主题到配置文件
            theme_manager.save_custom_themes()
            
            # 重新加载主题列表
            self.load_theme_list()
            # 选择保存的主题
            self.theme_list.setCurrentText(new_theme_name)
            
            # 应用主题
            if self.parent_window:
                self.parent_window.change_theme(new_theme_name)
            
            # 保存配置
            config_manager.set("theme", new_theme_name)
            config_manager.save()
            
            # 刷新主界面的主题列表
            if self.parent_window:
                self.parent_window.refresh_theme_list()
            
            # 显示保存成功消息
            QMessageBox.information(self, "成功", f"主题 '{new_theme_name}' 保存成功！")
            
            # 不关闭窗口，让用户可以继续编辑
            # self.close()
        except Exception as e:
            print(f"保存主题失败: {e}")
            QMessageBox.warning(self, "错误", f"保存主题失败: {e}")

    def reset_to_default(self):
        """恢复默认主题设置"""
        try:
            # 获取默认主题（浅色主题）
            default_theme = theme_manager.get_theme("light")
            if default_theme:
                self.theme = default_theme.copy()
            else:
                # 如果浅色主题不存在，使用内置默认值
                self.theme = {
                    "name": "自定义主题",
                    "type": "light",
                    "font_family": "Microsoft YaHei",
                    "font_size": 12,
                    "font_weight": "normal",
                    "editor_bg": "#ffffff",
                    "editor_fg": "#333333",
                    "editor_line": "#f0f0f0",
                    "editor_selection": "#cce8ff",
                    "preview_bg": "#ffffff",
                    "preview_fg": "#333333",
                    "preview_link": "#0066cc",
                    "preview_code_bg": "#f5f5f5",
                    "preview_border": "#e0e0e0",
                    "toolbar_bg": "#f8f8f8",
                    "menu_bg": "#f8f8f8",
                    "statusbar_bg": "#f0f0f0",
                    "tab_bg": "#e8e8e8",
                    "tab_selected": "#ffffff",
                    "button_bg": "#e0e0e0",
                    "button_fg": "#333333",
                    "gradient": False,
                    "accent": "#0066cc",
                    "description": "用户自定义主题"
                }
            
            # 更新UI控件
            self.editor_bg.setStyleSheet(f"background-color: {self.theme.get('editor_bg', '#ffffff')};")
            self.editor_fg.setStyleSheet(f"background-color: {self.theme.get('editor_fg', '#333333')};")
            self.preview_bg.setStyleSheet(f"background-color: {self.theme.get('preview_bg', '#ffffff')};")
            self.preview_fg.setStyleSheet(f"background-color: {self.theme.get('preview_fg', '#333333')};")
            self.preview_link.setStyleSheet(f"background-color: {self.theme.get('preview_link', '#0066cc')};")
            self.toolbar_bg.setStyleSheet(f"background-color: {self.theme.get('toolbar_bg', '#f8f8f8')};")
            self.statusbar_bg.setStyleSheet(f"background-color: {self.theme.get('statusbar_bg', '#f0f0f0')};")
            
            # 更新字体设置
            # 中文字体
            chinese_fonts = [
                "Microsoft YaHei", "SimSun", "SimHei", "FangSong", "KaiTi", "Microsoft YaHei UI",
                "Microsoft JhengHei", "PingFang SC", "Heiti TC", "WenQuanYi Micro Hei", "Source Han Sans"
            ]
            # 英文字体
            english_fonts = [
                "Consolas", "Segoe UI", "Arial", "Georgia", "Courier New", "Trebuchet MS",
                "Calibri", "Cambria", "Times New Roman", "Verdana", "Tahoma", "Impact", "Comic Sans MS",
                "Arial Black", "Lucida Console", "Garamond", "Book Antiqua", "Century Gothic"
            ]
            # 合并字体列表，中文字体在前
            font_families = chinese_fonts + english_fonts
            current_font = self.theme.get("font_family", "Microsoft YaHei")
            if current_font in font_families:
                self.font_family.setCurrentText(current_font)
            else:
                self.font_family.setCurrentText("Microsoft YaHei")
            
            self.font_size.setValue(self.theme.get("font_size", 12))
            
            current_weight = self.theme.get("font_weight", "normal")
            if current_weight in ["normal", "400", "500", "600", "700"]:
                self.font_weight.setCurrentText(current_weight)
            else:
                self.font_weight.setCurrentText("normal")
            
            current_type = self.theme.get("type", "light")
            if current_type in ["light", "dark"]:
                self.theme_type.setCurrentText(current_type)
            else:
                self.theme_type.setCurrentText("light")
            
            self.gradient.setChecked(self.theme.get("gradient", False))
            
            # 直接保存主题
            self.save_theme()
        except Exception as e:
            print(f"恢复默认主题失败: {e}")
            QMessageBox.warning(self, "错误", f"恢复默认主题失败: {e}")

    def load_theme_list(self):
        """加载主题列表"""
        self.theme_list.clear()
        for theme_key in theme_manager.get_theme_names():
            display_name = theme_manager.get_theme_display_name(theme_key)
            self.theme_list.addItem(display_name, theme_key)

    def on_theme_selected(self, index):
        """主题选择事件处理"""
        if index >= 0:
            theme_key = self.theme_list.itemData(index)
            if theme_key:
                # 加载选中的主题
                selected_theme = theme_manager.get_theme(theme_key)
                if selected_theme:
                    self.theme = selected_theme.copy()
                    self.theme_name = theme_key
                    # 更新UI控件
                    self.update_ui_from_theme()
                    # 立即应用主题到主界面
                    if self.parent_window:
                        self.parent_window.change_theme(theme_key)
                    # 保存配置
                    config_manager.set("theme", theme_key)
                    config_manager.save()
                    # 刷新主界面的主题列表
                    if self.parent_window:
                        self.parent_window.refresh_theme_list()

    def update_ui_from_theme(self):
        """根据主题更新UI控件"""
        # 更新颜色按钮
        self.editor_bg.setStyleSheet(f"background-color: {self.theme.get('editor_bg', '#ffffff')};")
        self.editor_fg.setStyleSheet(f"background-color: {self.theme.get('editor_fg', '#333333')};")
        self.preview_bg.setStyleSheet(f"background-color: {self.theme.get('preview_bg', '#ffffff')};")
        self.preview_fg.setStyleSheet(f"background-color: {self.theme.get('preview_fg', '#333333')};")
        self.preview_link.setStyleSheet(f"background-color: {self.theme.get('preview_link', '#0066cc')};")
        self.toolbar_bg.setStyleSheet(f"background-color: {self.theme.get('toolbar_bg', '#f8f8f8')};")
        self.statusbar_bg.setStyleSheet(f"background-color: {self.theme.get('statusbar_bg', '#f0f0f0')};")
        
        # 更新字体设置
        # 中文字体
        chinese_fonts = [
            "Microsoft YaHei", "SimSun", "SimHei", "FangSong", "KaiTi", "Microsoft YaHei UI",
            "Microsoft JhengHei", "PingFang SC", "Heiti TC", "WenQuanYi Micro Hei", "Source Han Sans"
        ]
        # 英文字体
        english_fonts = [
            "Consolas", "Segoe UI", "Arial", "Georgia", "Courier New", "Trebuchet MS",
            "Calibri", "Cambria", "Times New Roman", "Verdana", "Tahoma", "Impact", "Comic Sans MS",
            "Arial Black", "Lucida Console", "Garamond", "Book Antiqua", "Century Gothic"
        ]
        # 合并字体列表，中文字体在前
        font_families = chinese_fonts + english_fonts
        current_font = self.theme.get("font_family", "Microsoft YaHei")
        if current_font in font_families:
            self.font_family.setCurrentText(current_font)
        else:
            self.font_family.setCurrentText("Microsoft YaHei")
        
        self.font_size.setValue(self.theme.get("font_size", 12))
        
        current_weight = self.theme.get("font_weight", "normal")
        if current_weight in ["normal", "400", "500", "600", "700"]:
            self.font_weight.setCurrentText(current_weight)
        else:
            self.font_weight.setCurrentText("normal")
        
        current_type = self.theme.get("type", "light")
        if current_type in ["light", "dark"]:
            self.theme_type.setCurrentText(current_type)
        else:
            self.theme_type.setCurrentText("light")
        
        self.gradient.setChecked(self.theme.get("gradient", False))

    def delete_theme(self):
        """删除自定义主题"""
        try:
            # 检查当前主题是否是默认主题
            default_themes = ["light", "dark", "azure", "mint", "sunset", "sakura", "night", "carbon", "purple", "forest", "midnight", "charcoal", "amethyst", "ocean", "neon", "sunrise", "candy", "space"]
            if self.theme_name in default_themes:
                QMessageBox.warning(self, "错误", "默认主题不能删除！")
                return
            
            # 确认删除
            reply = QMessageBox.question(self, "确认删除", f"确定要删除主题 '{self.theme.get('name', self.theme_name)}' 吗？",
                                       QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.Yes:
                # 从主题管理器中删除主题
                if self.theme_name in theme_manager.themes:
                    del theme_manager.themes[self.theme_name]
                
                # 保存自定义主题到配置文件
                theme_manager.save_custom_themes()
                
                # 重新加载主题列表
                self.load_theme_list()
                
                # 选择一个默认主题
                self.theme_list.setCurrentIndex(0)
                theme_key = self.theme_list.itemData(0)
                if theme_key:
                    selected_theme = theme_manager.get_theme(theme_key)
                    if selected_theme:
                        self.theme = selected_theme.copy()
                        self.theme_name = theme_key
                        self.update_ui_from_theme()
                
                # 刷新主界面的主题列表
                if self.parent_window:
                    self.parent_window.refresh_theme_list()
                
                # 显示删除成功消息
                QMessageBox.information(self, "成功", f"主题 '{self.theme.get('name', self.theme_name)}' 删除成功！")
        except Exception as e:
            print(f"删除主题失败: {e}")
            QMessageBox.warning(self, "错误", f"删除主题失败: {e}")

    def on_setting_changed(self):
        """设置变化时的处理函数"""
        try:
            # 更新主题设置
            self.theme["font_family"] = self.font_family.currentText()
            self.theme["font_size"] = self.font_size.value()
            self.theme["font_weight"] = self.font_weight.currentText()
            self.theme["type"] = self.theme_type.currentText()
            self.theme["gradient"] = self.gradient.isChecked()
        except Exception as e:
            print(f"设置变化处理失败: {e}")

    def apply_theme(self):
        """应用当前主题到主界面"""
        try:
            # 更新主题设置
            self.theme["font_family"] = self.font_family.currentText()
            self.theme["font_size"] = self.font_size.value()
            self.theme["font_weight"] = self.font_weight.currentText()
            self.theme["type"] = self.theme_type.currentText()
            self.theme["gradient"] = self.gradient.isChecked()
            
            # 确保所有必要的颜色值都存在
            required_colors = [
                "editor_bg", "editor_fg", "editor_line", "editor_selection",
                "preview_bg", "preview_fg", "preview_link", "preview_code_bg", "preview_border",
                "toolbar_bg", "menu_bg", "statusbar_bg", "tab_bg", "tab_selected",
                "button_bg", "button_fg"
            ]
            for color_key in required_colors:
                if color_key not in self.theme:
                    # 如果颜色不存在，设置默认值
                    if self.theme.get("type") == "dark":
                        self.theme[color_key] = "#333333" if "bg" in color_key else "#ffffff"
                    else:
                        self.theme[color_key] = "#ffffff" if "bg" in color_key else "#333333"
            
            # 应用主题到主界面
            if self.parent_window:
                # 从下拉框中获取当前选中的主题
                current_index = self.theme_list.currentIndex()
                if current_index >= 0:
                    current_theme_name = self.theme_list.itemData(current_index)
                    # 更新主题管理器中的主题
                    theme_manager.themes[current_theme_name] = self.theme
                    # 应用主题
                    self.parent_window.change_theme(current_theme_name)
                    # 刷新主界面的主题列表
                    self.parent_window.refresh_theme_list()
                    # 选择当前主题
                    main_window_index = self.parent_window.theme_combo.findData(current_theme_name)
                    if main_window_index >= 0:
                        self.parent_window.theme_combo.setCurrentIndex(main_window_index)
        except Exception as e:
            print(f"应用主题失败: {e}")





class MainWindow(QMainWindow):
    """主窗口"""

    def __init__(self):
        super().__init__()
        self.theme = config_manager.get("theme", DEFAULT_THEME)
        self.zoom_level = config_manager.get("zoom_level", 100)
        self.find_replace_dialog = None

        self.outline_dock = None
        self.outline_tree = None
        self.current_outline = []



        self.init_ui()
        self.load_settings()
        self.center_window()

        # 不默认创建新标签，用户可以通过新建按钮创建

    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle("Markdown Viewer")

        # 启用拖放功能
        self.setAcceptDrops(True)

        self.create_menu_bar()
        self.create_tool_bar()
        self.create_status_bar()
        self.create_tab_widget()
        self.create_outline_dock()

        # 加载编辑器和大纲的可见状态
        editor_visible = config_manager.get("editor.visible", True)
        outline_visible = config_manager.get("outline.visible", True)
        
        # 设置编辑器可见状态
        self.btn_toggle_editor.setChecked(editor_visible)
        self.toggle_editor()
        
        # 设置大纲可见状态
        self.outline_action.setChecked(outline_visible)
        self.btn_toggle_outline.setChecked(outline_visible)
        self.toggle_outline()

        self.apply_theme(self.theme)

        self.status_timer = QTimer()
        self.status_timer.timeout.connect(self.update_status)
        self.status_timer.start(500)

        self.setStyleSheet(theme_manager.get_main_window_stylesheet(self.theme))

    def event(self, event):
        """事件处理"""
        if event.type() == event.Type.MouseButtonDblClick:
            if event.button() == Qt.MouseButton.LeftButton:
                self.open_file()
                return True
        return super().event(event)

    def create_menu_bar(self):
        """创建菜单栏"""
        menubar = self.menuBar()

        file_menu = menubar.addMenu("文件(&F)")

        new_action = QAction("新建(&N)", self)
        new_action.setShortcut(QKeySequence.StandardKey.New)
        new_action.triggered.connect(self.new_tab)
        file_menu.addAction(new_action)

        open_action = QAction("打开(&O)...", self)
        open_action.setShortcut(QKeySequence.StandardKey.Open)
        open_action.triggered.connect(self.open_file)
        file_menu.addAction(open_action)
        
        open_web_action = QAction("打开网页(&W)...", self)
        open_web_action.setShortcut(QKeySequence("Ctrl+W"))
        open_web_action.triggered.connect(self.open_web_page)
        file_menu.addAction(open_web_action)

        save_action = QAction("保存(&S)", self)
        save_action.setShortcut(QKeySequence.StandardKey.Save)
        save_action.triggered.connect(self.save_file)
        file_menu.addAction(save_action)

        save_as_action = QAction("另存为(&A)...", self)
        save_as_action.setShortcut(QKeySequence("Ctrl+Shift+S"))
        save_as_action.triggered.connect(self.save_file_as)
        file_menu.addAction(save_as_action)

        file_menu.addSeparator()

        recent_menu = menubar.addMenu("最近打开")
        self.update_recent_files_menu(recent_menu)

        file_menu.addSeparator()

        exit_action = QAction("退出(&X)", self)
        exit_action.setShortcut(QKeySequence.StandardKey.Quit)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        edit_menu = menubar.addMenu("编辑(&E)")

        undo_action = QAction("撤销(&U)", self)
        undo_action.setShortcut(QKeySequence.StandardKey.Undo)
        edit_menu.addAction(undo_action)

        redo_action = QAction("重做(&R)", self)
        redo_action.setShortcut(QKeySequence.StandardKey.Redo)
        edit_menu.addAction(redo_action)

        edit_menu.addSeparator()

        cut_action = QAction("剪切(&T)", self)
        cut_action.setShortcut(QKeySequence.StandardKey.Cut)
        edit_menu.addAction(cut_action)

        copy_action = QAction("复制(&C)", self)
        copy_action.setShortcut(QKeySequence.StandardKey.Copy)
        edit_menu.addAction(copy_action)

        paste_action = QAction("粘贴(&P)", self)
        paste_action.setShortcut(QKeySequence.StandardKey.Paste)
        edit_menu.addAction(paste_action)

        edit_menu.addSeparator()

        find_action = QAction("查找和替换(&F)...", self)
        find_action.setShortcut(QKeySequence("Ctrl+F"))
        find_action.triggered.connect(self.show_find_replace)
        edit_menu.addAction(find_action)

        view_menu = menubar.addMenu("视图(&V)")

        theme_menu = view_menu.addMenu("主题")

        for theme_key in theme_manager.get_theme_names():
            action = QAction(theme_manager.get_theme_display_name(theme_key), self)
            action.triggered.connect(lambda checked, k=theme_key: self.change_theme(k))
            theme_menu.addAction(action)

        view_menu.addSeparator()

        zoom_in_action = QAction("放大", self)
        zoom_in_action.setShortcut(QKeySequence.StandardKey.ZoomIn)
        zoom_in_action.triggered.connect(self.zoom_in)
        view_menu.addAction(zoom_in_action)

        zoom_out_action = QAction("缩小", self)
        zoom_out_action.setShortcut(QKeySequence.StandardKey.ZoomOut)
        zoom_out_action.triggered.connect(self.zoom_out)
        view_menu.addAction(zoom_out_action)

        reset_zoom_action = QAction("重置缩放", self)
        reset_zoom_action.triggered.connect(self.reset_zoom)
        view_menu.addAction(reset_zoom_action)

        view_menu.addSeparator()

        self.outline_action = QAction("文档大纲", self)
        self.outline_action.setCheckable(True)
        self.outline_action.setChecked(True)
        self.outline_action.triggered.connect(self.toggle_outline)
        view_menu.addAction(self.outline_action)

        help_menu = menubar.addMenu("帮助(&H)")

        register_assoc_action = QAction("并联打开(.md)", self)
        register_assoc_action.triggered.connect(self.register_file_association)
        help_menu.addAction(register_assoc_action)

        help_menu.addSeparator()

        about_action = QAction("关于(&A)", self)
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def create_tool_bar(self):
        """创建工具栏"""
        toolbar = QToolBar()
        toolbar.setMovable(False)
        self.addToolBar(toolbar)

        new_action = QAction("新建", self)
        new_action.triggered.connect(self.new_tab)
        toolbar.addAction(new_action)

        open_action = QAction("打开", self)
        open_action.triggered.connect(self.open_file)
        toolbar.addAction(open_action)

        save_action = QAction("保存", self)
        save_action.triggered.connect(self.save_file)
        toolbar.addAction(save_action)

        open_web_action = QAction("打开网页", self)
        open_web_action.triggered.connect(self.open_web_page)
        toolbar.addAction(open_web_action)

        toolbar.addSeparator()

        # 主题选择
        self.theme_combo = QComboBox()
        for theme_key in theme_manager.get_theme_names():
            self.theme_combo.addItem(
                theme_manager.get_theme_display_name(theme_key), theme_key
            )

        current_index = self.theme_combo.findData(self.theme)
        if current_index >= 0:
            self.theme_combo.setCurrentIndex(current_index)

        self.theme_combo.currentIndexChanged.connect(self.on_theme_changed)
        toolbar.addWidget(self.theme_combo)

        # 随机主题按钮
        self.btn_random_theme = QAction("随机主题", self)
        self.btn_random_theme.triggered.connect(self.generate_random_theme)
        toolbar.addAction(self.btn_random_theme)

        toolbar.addSeparator()

        # 缩放显示和滑块
        self.zoom_label = QLabel(f"{self.zoom_level}%")
        toolbar.addWidget(self.zoom_label)

        # 添加缩放滑块
        from PyQt6.QtWidgets import QSlider
        self.zoom_slider = QSlider(Qt.Orientation.Horizontal)
        self.zoom_slider.setMinimum(20)
        self.zoom_slider.setMaximum(300)
        self.zoom_slider.setValue(self.zoom_level)
        self.zoom_slider.setFixedWidth(195)  # 150 * 1.3
        self.zoom_slider.valueChanged.connect(self.on_zoom_slider_changed)
        toolbar.addWidget(self.zoom_slider)

        toolbar.addSeparator()

        self.btn_toggle_outline = QAction("大纲", self)
        self.btn_toggle_outline.setCheckable(True)
        self.btn_toggle_outline.setChecked(True)
        self.btn_toggle_outline.triggered.connect(self.toggle_outline)
        toolbar.addAction(self.btn_toggle_outline)

        self.btn_toggle_editor = QAction("编辑", self)
        self.btn_toggle_editor.setCheckable(True)
        self.btn_toggle_editor.setChecked(True)
        self.btn_toggle_editor.triggered.connect(self.toggle_editor)
        toolbar.addAction(self.btn_toggle_editor)

        toolbar.addSeparator()



        # 自定义主题按钮
        self.btn_custom_theme = QAction("自定义主题", self)
        self.btn_custom_theme.triggered.connect(self.show_custom_theme)
        toolbar.addAction(self.btn_custom_theme)

    def create_status_bar(self):
        """创建状态栏"""
        self.statusbar = QStatusBar()
        self.setStatusBar(self.statusbar)

        self.status_label = QLabel("就绪")
        self.statusbar.addWidget(self.status_label)

        self.cursor_label = QLabel("行: 1, 列: 1")
        self.statusbar.addPermanentWidget(self.cursor_label)

        self.stats_label = QLabel("字数: 0")
        self.statusbar.addPermanentWidget(self.stats_label)

    def create_tab_widget(self):
        """创建标签页组件"""
        self.tab_widget = MarkdownTabWidget()
        self.setCentralWidget(self.tab_widget)

        self.tab_widget.currentChanged.connect(self.on_tab_changed)

    def create_outline_dock(self):
        """创建大纲侧边栏"""
        self.outline_dock = QDockWidget("文档大纲", self)
        self.outline_dock.setAllowedAreas(
            Qt.DockWidgetArea.LeftDockWidgetArea | Qt.DockWidgetArea.RightDockWidgetArea
        )

        self.outline_tree = QTreeWidget()
        self.outline_tree.setHeaderHidden(True)
        self.outline_tree.itemClicked.connect(self.on_outline_item_clicked)
        self.outline_tree.setIndentation(16)
        self.outline_tree.setUniformRowHeights(True)

        self.outline_dock.setWidget(self.outline_tree)
        self.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.outline_dock)

    def update_outline_theme(self):
        """更新大纲主题样式"""
        theme = theme_manager.get_theme(self.theme)

        # 确保暗黑模式下使用浅色文本，浅色主题时使用深色文本
        is_dark = theme.get("type") == "dark"
        if is_dark:
            # 对于暗黑模式，强制使用亮色文本
            text_color = "#ffffff"
        else:
            # 对于浅色主题，强制使用深色文本
            text_color = "#333333"

        # 获取字体设置
        font_family = theme.get('font_family', 'Microsoft YaHei')
        font_size = theme.get('font_size', 12)
        font_weight = theme.get('font_weight', 'normal')

        style = """QTreeWidget {
                background-color: %s;
                color: %s;
                border: none;
                font-family: %s;
                font-size: %spx;
                font-weight: %s;
                padding: 4px;
            }
            QTreeWidget::item {
                padding: 4px;
                border-radius: 3px;
            }
            QTreeWidget::item:hover {
                background-color: %s;
                color: %s;
            }
            QTreeWidget::item:selected {
                background-color: %s;
                color: white;
            }
            QDockWidget {
                background-color: %s;
                color: %s;
                font-family: %s;
                font-size: %spx;
                font-weight: %s;
            }
            QDockWidget::title {
                background-color: %s;
                color: %s;
                padding: 6px;
                font-weight: bold;
                font-family: %s;
                font-size: %spx;
            }
        """ % (
            theme["editor_bg"],
            text_color,
            font_family,
            font_size,
            font_weight,
            theme["editor_selection"],
            text_color,
            theme["preview_link"],
            theme["editor_bg"],
            text_color,
            font_family,
            font_size,
            font_weight,
            theme.get('toolbar_bg', theme.get('editor_bg', '#ffffff')),
            text_color,
            font_family,
            font_size
        )
        self.outline_tree.setStyleSheet(style)
        self.outline_dock.setStyleSheet(style)
        
        # 更新现有大纲项的文本颜色
        from PyQt6.QtGui import QColor
        q_color = QColor(text_color)
        
        # 递归更新所有大纲项
        def update_items(item):
            if item:
                item.setForeground(0, q_color)
                for i in range(item.childCount()):
                    update_items(item.child(i))
        
        # 从根节点开始更新
        for i in range(self.outline_tree.topLevelItemCount()):
            update_items(self.outline_tree.topLevelItem(i))

    def load_settings(self):
        """加载设置"""
        window_config = config_manager.get("window", {})

        width = window_config.get("width", 1200)
        height = window_config.get("height", 800)
        x = window_config.get("x", 100)
        y = window_config.get("y", 100)

        self.resize(width, height)
        self.move(x, y)

        if window_config.get("maximized", False):
            self.showMaximized()

        if window_config.get("fullscreen", False):
            self.showFullScreen()
        
        # 加载分割器状态
        splitter_sizes = config_manager.get("splitter.sizes", None)
        if splitter_sizes:
            try:
                # 延迟加载分割器状态，确保标签页已创建
                from PyQt6.QtCore import QTimer
                QTimer.singleShot(100, lambda: self.load_splitter_state(splitter_sizes))
            except Exception as e:
                print(f"加载分割器状态失败: {e}")
        
        # 加载编辑器和大纲的可见状态
        editor_visible = config_manager.get("editor.visible", True)
        outline_visible = config_manager.get("outline.visible", True)
        
        # 设置编辑器可见状态
        self.btn_toggle_editor.setChecked(editor_visible)
        
        # 设置大纲可见状态
        self.btn_toggle_outline.setChecked(outline_visible)
        
        # 加载缩放级别
        zoom_level = config_manager.get("zoom_level", 100)
        self.zoom_level = zoom_level
        self.zoom_label.setText(f"{zoom_level}%")
        self.zoom_slider.setValue(zoom_level)
        
    def load_splitter_state(self, splitter_sizes):
        """加载分割器状态"""
        try:
            current_tab = self.tab_widget.get_current_tab()
            if current_tab and hasattr(current_tab, 'splitter'):
                current_tab.splitter.setSizes(splitter_sizes)
        except Exception as e:
            print(f"设置分割器状态失败: {e}")

    def center_window(self):
        """居中窗口"""
        screen = QApplication.primaryScreen()
        if screen:
            screen_geometry = screen.geometry()
            x = (screen_geometry.width() - self.width()) // 2
            y = (screen_geometry.height() - self.height()) // 2
            self.move(x, y)

    def apply_theme(self, theme_name):
        """应用主题"""
        theme_manager.set_theme(theme_name)
        self.theme = theme_name

        self.setStyleSheet(theme_manager.get_main_window_stylesheet(theme_name))

        palette = theme_manager.get_palette(theme_name)
        if palette:
            self.setPalette(palette)

        theme = theme_manager.get_theme(theme_name)

        # 检查是否为深色主题
        is_dark = theme.get("type") == "dark"
        
        # 为深色主题使用更亮的颜色以提高对比度
        if is_dark:
            # 对于深色主题，使用更亮的颜色
            fg_color = theme.get("preview_fg", "#ffffff")
            # 确保颜色足够亮
            if fg_color in ["#d4d4d4", "#c9d1d9", "#e0e0e0", "#cdd6f4", "#d4e4d4"]:
                # 这些颜色在深色背景上可能不够亮，使用更亮的替代色
                fg_color = "#ffffff"
        else:
            fg_color = theme["editor_fg"]
        
        bg_color = theme.get('toolbar_bg', theme.get('editor_bg', '#ffffff'))

        # 更新按钮样式
        button_bg = theme.get('button_bg', '#e0e0e0')
        button_fg = theme.get('button_fg', theme.get('editor_fg', '#333333'))
        button_style = f"QPushButton {{ background-color: {button_bg}; color: {button_fg}; }}"
        for toolbar in self.findChildren(QToolBar):
            for action in toolbar.actions():
                widget = toolbar.widgetForAction(action)
                if widget and hasattr(widget, 'setStyleSheet'):
                    widget.setStyleSheet(button_style)

        # 更新缩放值标签颜色
        zoom_style = f"color: {fg_color}; font-weight: bold; font-size: 12px; background: transparent;"
        self.zoom_label.setStyleSheet(zoom_style)

        self.status_label.setStyleSheet(f"color: {fg_color};")
        self.cursor_label.setStyleSheet(f"color: {fg_color};")
        self.stats_label.setStyleSheet(f"color: {fg_color};")

        self.update_outline_theme()

        for i in range(self.tab_widget.count()):
            tab = self.tab_widget.widget(i)
            if tab:
                tab.apply_theme(theme_name)

    def change_theme(self, theme_name):
        """更改主题"""
        self.apply_theme(theme_name)
        config_manager.set("theme", theme_name)
        config_manager.save()
    
    def generate_random_theme(self):
        """生成随机主题"""
        try:
            # 生成随机主题
            random_theme_id = theme_manager.generate_random_theme()
            
            # 刷新主题列表
            self.refresh_theme_list()
            
            # 选择新生成的随机主题
            current_index = self.theme_combo.findData(random_theme_id)
            if current_index >= 0:
                self.theme_combo.setCurrentIndex(current_index)
            
            # 显示成功消息
            QMessageBox.information(self, "成功", f"随机主题 '{theme_manager.get_theme_display_name(random_theme_id)}' 生成成功！")
        except Exception as e:
            print(f"生成随机主题失败: {e}")
            QMessageBox.warning(self, "错误", f"生成随机主题失败: {e}")

    def refresh_theme_list(self):
        """刷新主题列表"""
        # 刷新主题下拉框
        self.theme_combo.clear()
        for theme_key in theme_manager.get_theme_names():
            self.theme_combo.addItem(
                theme_manager.get_theme_display_name(theme_key), theme_key
            )
        
        # 选择当前主题
        current_index = self.theme_combo.findData(self.theme)
        if current_index >= 0:
            self.theme_combo.setCurrentIndex(current_index)
        
        # 刷新主题菜单
        view_menu = self.menuBar().findChild(QMenu, "view_menu")
        if not view_menu:
            # 如果找不到view_menu，重新获取
            for action in self.menuBar().actions():
                if action.text() == "视图(&V)":
                    view_menu = action.menu()
                    break
        
        if view_menu:
            # 找到主题子菜单
            theme_menu = None
            for action in view_menu.actions():
                if action.text() == "主题":
                    theme_menu = action.menu()
                    break
            
            if theme_menu:
                # 清空主题菜单
                theme_menu.clear()
                # 重新添加主题
                for theme_key in theme_manager.get_theme_names():
                    action = QAction(theme_manager.get_theme_display_name(theme_key), self)
                    action.triggered.connect(lambda checked, k=theme_key: self.change_theme(k))
                    theme_menu.addAction(action)

    def closeEvent(self, event):
        """关闭事件处理"""
        # 保存窗口状态
        window_config = {
            "width": self.width(),
            "height": self.height(),
            "x": self.x(),
            "y": self.y(),
            "maximized": self.isMaximized(),
            "fullscreen": self.isFullScreen()
        }
        config_manager.set("window", window_config)
        
        # 保存分割器状态
        current_tab = self.tab_widget.get_current_tab()
        if current_tab and hasattr(current_tab, 'splitter'):
            splitter_sizes = current_tab.splitter.sizes()
            config_manager.set("splitter.sizes", splitter_sizes)
        
        # 保存编辑器和大纲的可见状态
        config_manager.set("editor.visible", self.btn_toggle_editor.isChecked())
        config_manager.set("outline.visible", self.btn_toggle_outline.isChecked())
        
        # 保存缩放级别
        config_manager.set("zoom_level", self.zoom_level)
        
        # 保存所有设置
        config_manager.save()
        
        # 继续关闭事件
        event.accept()

    def on_theme_changed(self, index):
        """主题下拉框改变"""
        theme_key = self.theme_combo.itemData(index)
        if theme_key:
            self.change_theme(theme_key)

    def new_tab(self, file_path=None):
        """新建标签页"""
        try:
            if file_path:
                file_path = os.path.normpath(os.path.abspath(file_path))
                for i in range(self.tab_widget.count()):
                    tab = self.tab_widget.widget(i)
                    if tab and tab.get_file_path():
                        existing_path = os.path.normpath(
                            os.path.abspath(tab.get_file_path())
                        )
                        if existing_path == file_path:
                            self.tab_widget.setCurrentIndex(i)
                            return

            index, tab = self.tab_widget.add_tab(file_path)
            # 确保新标签页的编辑面板显示状态与当前按钮状态一致
            if hasattr(tab, 'editor_container'):
                is_checked = self.btn_toggle_editor.isChecked()
                if is_checked:
                    tab.editor_container.show()
                else:
                    tab.editor_container.hide()
            self.tab_widget.setCurrentIndex(index)
        except Exception as e:
            print(f"新建标签页错误: {e}")
            # 显示错误消息
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.warning(self, "错误", f"打开文件失败: {e}")

    def new_web_tab(self, url):
        """新建网页标签页"""
        try:
            index, tab = self.tab_widget.add_web_tab(url)
            # 确保新标签页的编辑面板显示状态与当前按钮状态一致
            if hasattr(tab, 'editor_container'):
                is_checked = self.btn_toggle_editor.isChecked()
                if is_checked:
                    tab.editor_container.show()
                else:
                    tab.editor_container.hide()
            self.tab_widget.setCurrentIndex(index)
        except Exception as e:
            print(f"新建网页标签页错误: {e}")
            # 显示错误消息
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.warning(self, "错误", f"打开网页失败: {e}")

    def open_file(self):
        """打开文件"""
        last_dir = config_manager.get_last_directory()

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "打开文件",
            last_dir if last_dir else "",
            "Markdown Files (*.md *.markdown);;Text Files (*.txt);;Web Files (*.html *.htm *.xhtml);;All Files (*.*)",
        )

        if file_path:
            config_manager.set_last_directory(os.path.dirname(file_path))
            config_manager.add_recent_file(file_path)
            
            # 检查文件扩展名
            ext = os.path.splitext(file_path)[1].lower()
            if ext in ['.html', '.htm', '.xhtml']:
                # 对于网页文件，使用网页标签页打开
                # 构建文件URL
                import urllib.parse
                file_url = 'file:///' + urllib.parse.quote(file_path.replace('\\', '/'))
                index, tab = self.tab_widget.add_web_tab(file_url)
                # 确保新标签页的编辑面板显示状态与当前按钮状态一致
                if hasattr(tab, 'editor_container'):
                    is_checked = self.btn_toggle_editor.isChecked()
                    if is_checked:
                        tab.editor_container.show()
                    else:
                        tab.editor_container.hide()
                self.tab_widget.setCurrentIndex(index)
            else:
                # 其他文件使用普通标签页打开
                self.new_tab(file_path)

    def save_file(self):
        """保存文件"""
        tab = self.tab_widget.get_current_tab()
        if not tab:
            return

        if tab.get_file_path():
            tab.save_file()
        else:
            self.save_file_as()

    def save_file_as(self):
        """另存为"""
        tab = self.tab_widget.get_current_tab()
        if not tab:
            return

        last_dir = config_manager.get_last_directory()

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "另存为",
            last_dir if last_dir else "",
            "Markdown Files (*.md);;Text Files (*.txt);;All Files (*.*)",
        )

        if file_path:
            if tab.save_file(file_path):
                config_manager.add_recent_file(file_path)
                config_manager.set_last_directory(os.path.dirname(file_path))

    def update_recent_files_menu(self, menu):
        """更新最近文件菜单"""
        menu.clear()

        recent_files = config_manager.get_recent_files()

        if not recent_files:
            action = QAction("无最近文件", self)
            action.setEnabled(False)
            menu.addAction(action)
        else:
            for file_path in recent_files:
                file_name = get_file_name(file_path)
                action = QAction(file_name, self)
                action.setData(file_path)
                action.triggered.connect(
                    lambda checked, p=file_path: self.open_recent_file(p)
                )
                menu.addAction(action)

            menu.addSeparator()

            clear_action = QAction("清除最近文件", self)
            clear_action.triggered.connect(self.clear_recent_files)
            menu.addAction(clear_action)

    def open_recent_file(self, file_path):
        """打开最近文件"""
        if os.path.exists(file_path):
            self.new_tab(file_path)
        else:
            QMessageBox.warning(self, "文件不存在", f"文件 {file_path} 不存在")
            config_manager.clear_recent_files()
    
    def open_web_page(self):
        """打开网页"""
        from PyQt6.QtWidgets import QInputDialog, QComboBox, QVBoxLayout, QLabel, QDialog
        from PyQt6.QtGui import QClipboard
        import re
        
        # 创建自定义对话框
        dialog = QDialog(self)
        dialog.setWindowTitle("打开网页")
        dialog.setMinimumWidth(600)  # 增加弹窗宽度
        
        layout = QVBoxLayout(dialog)
        
        # 添加标签
        label = QLabel("请输入URL:", dialog)
        layout.addWidget(label)
        
        # 检查剪贴板中是否有网址
        clipboard = QApplication.clipboard()
        clipboard_text = clipboard.text().strip()
        
        # 检查是否是有效的网址格式
        url_pattern = r'^(https?:\/\/)?([\da-z.-]+)\.([a-z.]{2,6})([/\w .-]*)*\/?$'
        default_url = ""
        
        if clipboard_text and re.match(url_pattern, clipboard_text):
            # 确保URL格式正确
            if not clipboard_text.startswith(('http://', 'https://')):
                default_url = 'https://' + clipboard_text
            else:
                default_url = clipboard_text
        
        # 创建URL输入框
        url_input = QLineEdit(dialog)
        url_input.setText(default_url)
        layout.addWidget(url_input)
        
        # 添加最近访问的地址列表
        recent_label = QLabel("最近访问:", dialog)
        layout.addWidget(recent_label)
        
        recent_urls = config_manager.get("recent_urls", [])
        recent_combo = QComboBox(dialog)
        if recent_urls:
            recent_combo.addItems(recent_urls)
        else:
            recent_combo.addItem("无最近访问记录")
            recent_combo.setEnabled(False)
        layout.addWidget(recent_combo)
        
        # 添加按钮
        button_box = QHBoxLayout()
        ok_button = QPushButton("确定", dialog)
        cancel_button = QPushButton("取消", dialog)
        button_box.addWidget(ok_button)
        button_box.addWidget(cancel_button)
        layout.addLayout(button_box)
        
        # 连接信号
        ok_button.clicked.connect(dialog.accept)
        cancel_button.clicked.connect(dialog.reject)
        recent_combo.currentTextChanged.connect(url_input.setText)
        
        # 显示对话框
        if dialog.exec() == QDialog.DialogCode.Accepted:
            url = url_input.text().strip()
            if url:
                # 确保URL格式正确
                if not url.startswith(('http://', 'https://')):
                    url = 'https://' + url
                
                # 添加网页标签页
                index, tab = self.tab_widget.add_web_tab(url)
                # 确保新标签页的编辑面板显示状态与当前按钮状态一致
                if hasattr(tab, 'editor_container'):
                    is_checked = self.btn_toggle_editor.isChecked()
                    if is_checked:
                        tab.editor_container.show()
                    else:
                        tab.editor_container.hide()
                self.tab_widget.setCurrentIndex(index)
                
                # 保存到最近访问列表
                recent_urls = config_manager.get("recent_urls", [])
                # 如果URL已存在，先移除
                if url in recent_urls:
                    recent_urls.remove(url)
                # 添加到列表开头
                recent_urls.insert(0, url)
                # 只保留最近10个
                recent_urls = recent_urls[:10]
                # 保存到配置
                config_manager.set("recent_urls", recent_urls)
                config_manager.save()

    def clear_recent_files(self):
        """清除最近文件"""
        config_manager.clear_recent_files()

    def show_find_replace(self):
        """显示查找替换对话框"""
        if not self.find_replace_dialog:
            self.find_replace_dialog = FindReplaceDialog(self)

        self.find_replace_dialog.show()
        self.find_replace_dialog.find_input.setFocus()

    def show_custom_theme(self):
        """显示自定义主题对话框"""
        try:
            dialog = CustomThemeDialog(self, self.theme)
            dialog.show()
        except Exception as e:
            print(f"显示自定义主题对话框失败: {e}")
            QMessageBox.warning(self, "错误", f"显示自定义主题对话框失败: {e}")

    def zoom_in(self):
        """放大"""
        self.zoom_level = min(self.zoom_level + 10, 200)
        self.apply_zoom()

    def zoom_out(self):
        """缩小"""
        self.zoom_level = max(self.zoom_level - 10, 50)
        self.apply_zoom()

    def reset_zoom(self):
        """重置缩放"""
        self.zoom_level = 100
        self.apply_zoom()

    def apply_zoom(self):
        """应用缩放"""
        self.zoom_label.setText(f"{self.zoom_level}%")
        if hasattr(self, 'zoom_slider'):
            self.zoom_slider.setValue(self.zoom_level)

        tab = self.tab_widget.get_current_tab()
        if tab:
            tab.set_zoom_level(self.zoom_level)

        config_manager.set("zoom_level", self.zoom_level)
        config_manager.save()

    def on_zoom_slider_changed(self, value):
        """缩放滑块值变化"""
        self.zoom_level = value
        self.apply_zoom()

    def toggle_outline(self):
        """切换大纲显示"""
        if self.outline_dock.isVisible():
            self.outline_dock.hide()
            self.btn_toggle_outline.setChecked(False)
            self.outline_action.setChecked(False)
            # 保存大纲可见状态
            config_manager.set("outline.visible", False)
            config_manager.save()
        else:
            self.outline_dock.show()
            self.btn_toggle_outline.setChecked(True)
            self.outline_action.setChecked(True)
            # 保存大纲可见状态
            config_manager.set("outline.visible", True)
            config_manager.save()

    def toggle_editor(self):
        """切换编辑面板显示"""
        # 获取当前按钮状态（已经自动切换）
        is_checked = self.btn_toggle_editor.isChecked()
        
        # 对所有打开的文档应用编辑面板显示/隐藏
        for i in range(self.tab_widget.count()):
            tab = self.tab_widget.widget(i)
            if tab:
                # 隐藏整个编辑容器，包括工具栏和编辑器
                if hasattr(tab, 'editor_container'):
                    if is_checked:
                        tab.editor_container.show()
                    else:
                        tab.editor_container.hide()
        
        # 保存编辑器可见状态
        config_manager.set("editor.visible", is_checked)
        config_manager.save()

    def register_file_association(self):
        """注册文件关联"""
        from PyQt6.QtWidgets import QMessageBox

        result = QMessageBox.question(
            self,
            "文件关联",
            "是否将 .md 文件关联到本程序？\n需要管理员权限才能修改系统注册表。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if result == QMessageBox.StandardButton.Yes:
            from markdown_viewer import register_file_association

            if register_file_association():
                QMessageBox.information(self, "成功", "文件关联注册成功！")
            else:
                QMessageBox.warning(
                    self, "失败", "文件关联注册失败，请以管理员权限运行程序。"
                )

    def update_outline(self):
        """更新大纲"""
        self.outline_tree.clear()

        tab = self.tab_widget.get_current_tab()
        if not tab:
            return

        content = tab.get_content()

        import re

        headings = []
        lines = content.split("\n")
        for i, line in enumerate(lines):
            match = re.match(r"^(#{1,6})\s+(.+)$", line.strip())
            if match:
                level = len(match.group(1))
                text = match.group(2).strip()
                headings.append({"level": level, "text": text, "line": i + 1})

        self.current_outline = headings

        # 获取主题信息以确定文本颜色
        theme = theme_manager.get_theme(self.theme)
        is_dark = theme.get("type") == "dark"
        if is_dark:
            # 对于暗黑模式，使用亮色文本
            text_color = QColor("#ffffff")
        else:
            # 对于浅色主题，使用深色文本
            text_color = QColor("#333333")

        for heading in headings:
            item = QTreeWidgetItem([heading["text"]])
            item.setData(0, Qt.ItemDataRole.UserRole, heading["line"])

            indent = (heading["level"] - 1) * 20
            item.setForeground(0, text_color)

            self.outline_tree.addTopLevelItem(item)

    def on_outline_item_clicked(self, item, column):
        """大纲项点击"""
        line_number = item.data(0, Qt.ItemDataRole.UserRole)
        if line_number:
            tab = self.tab_widget.get_current_tab()
            if tab:
                content = tab.get_content()
                lines = content.split("\n")
                total_lines = len(lines)

                if line_number <= total_lines:
                    percentage = (line_number / total_lines) * 100

                    script = f"""
                    (function() {{
                        var win = window;
                        var doc = document.documentElement;
                        var scrollTop = win.pageYOffset || doc.scrollTop;
                        var scrollHeight = doc.scrollHeight - win.innerHeight;
                        var targetScroll = (scrollHeight * {percentage}) / 100;
                        window.scrollTo({{top: targetScroll, behavior: 'smooth'}});
                        
                        // 高亮当前标题
                        var headings = document.querySelectorAll('h1, h2, h3, h4, h5, h6');
                        var clickedIndex = -1;
                        var currentIndex = 0;
                        for (var i = 0; i < headings.length; i++) {{
                            if (headings[i].textContent.trim()) {{
                                currentIndex++;
                                if (currentIndex >= {percentage} * headings.length / 100) {{
                                    if (clickedIndex === -1) clickedIndex = i;
                                }}
                            }}
                        }}
                        if (clickedIndex >= 0) {{
                            headings[clickedIndex].style.transition = 'all 0.3s';
                            headings[clickedIndex].style.backgroundColor = 'rgba(255, 200, 0, 0.4)';
                            headings[clickedIndex].style.padding = '4px';
                            headings[clickedIndex].style.borderRadius = '4px';
                            setTimeout(function() {{
                                headings[clickedIndex].style.backgroundColor = '';
                                headings[clickedIndex].style.padding = '';
                            }}, 2000);
                        }}
                    }})();
                    """
                    tab.preview.page().runJavaScript(script)

    def update_status(self):
        """更新状态栏"""
        tab = self.tab_widget.get_current_tab()
        if not tab:
            self.cursor_label.setText("行: 1, 列: 1")
            self.stats_label.setText("字数: 0")
            return

        line, col = tab.get_cursor_position()
        self.cursor_label.setText(f"行: {line}, 列: {col}")

        stats = tab.get_stats()
        self.stats_label.setText(f"字数: {stats['chars']}")

    def on_tab_changed(self, index):
        """标签页切换"""
        self.update_outline()
        self.update_status()

    def show_about(self):
        """显示关于对话框"""
        QMessageBox.about(
            self,
            "关于 Markdown Viewer",
            "Markdown Viewer v2.0.0\n\n"
            "一个现代化的 Markdown 文档编辑和预览工具\n\n"
            "功能特性:\n"
            "- 实时预览\n"
            "- 10种精美主题\n"
            "- 多标签页\n"
            "- 查找替换\n"
            "- AI翻译支持\n\n"
            "基于 PyQt6 + PyQtWebEngine 开发",
        )

    def dragEnterEvent(self, event):
        """拖放进入事件"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dragMoveEvent(self, event):
        """拖放移动事件"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        """拖放释放事件"""
        if event.mimeData().hasUrls():
            for url in event.mimeData().urls():
                file_path = url.toLocalFile()
                if file_path and os.path.exists(file_path):
                    # 确保文件路径是绝对路径
                    file_path = os.path.abspath(file_path)
                    # 检查文件扩展名，支持md、txt和csv文件
                    ext = os.path.splitext(file_path)[1].lower()
                    if ext in ['.md', '.markdown', '.txt', '.csv']:
                        config_manager.set_last_directory(os.path.dirname(file_path))
                        config_manager.add_recent_file(file_path)
                        self.new_tab(file_path)

    def closeEvent(self, event):
        """关闭事件"""
        # 关闭所有标签页
        for i in range(self.tab_widget.count() - 1, -1, -1):
            tab = self.tab_widget.widget(i)
            if tab:
                tab.close_tab()
        
        # 保存窗口状态
        window_state = {
            "width": self.width(),
            "height": self.height(),
            "x": self.x(),
            "y": self.y(),
            "maximized": self.isMaximized(),
            "fullscreen": self.isFullScreen(),
        }
        config_manager.set("window", window_state)
        
        # 保存主题设置
        config_manager.set("theme", self.theme)
        
        # 保存AI模型设置
        ai_settings = {
            "current_model": self.ai_engine.current_model,
            "current_address": self.ai_engine.current_address,
            "api_mode": self.ai_engine.api_mode,
            "api_key": self.ai_engine.api_key,
            "api_address": self.ai_engine.api_address
        }
        config_manager.set("ai", ai_settings)
        
        # 保存编辑器和大纲的可见状态
        config_manager.set("editor.visible", self.btn_toggle_editor.isChecked())
        config_manager.set("outline.visible", self.outline_dock.isVisible())
        
        # 保存缩放级别
        config_manager.set("zoom_level", self.zoom_level)
        
        # 保存配置
        config_manager.save()
        
        # 保存AI引擎配置
        from AI import save_config
        save_config(self.ai_engine)

        event.accept()
