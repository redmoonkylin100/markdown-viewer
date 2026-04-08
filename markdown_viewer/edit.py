#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
编辑工具栏模块
"""

from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QPushButton, QComboBox, QToolBar,
    QMenu, QLabel
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QIcon, QAction
from theme_manager import theme_manager


class EditToolbar(QToolBar):
    """编辑工具栏"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.setWindowTitle("编辑工具栏")
        self.setOrientation(Qt.Orientation.Horizontal)
        self.setMovable(False)
        self.setFloatable(False)
        # 初始化时应用当前主题
        self.set_theme(theme_manager.current_theme)
        
        self.init_ui()
    
    def set_theme(self, theme_name):
        """设置主题"""
        theme = theme_manager.get_theme(theme_name)
        if theme:
            # 获取主题颜色
            toolbar_bg = theme.get("toolbar_bg", "#f8f8f8")
            border_color = theme.get("preview_border", "#e0e0e0")
            button_fg = theme.get("button_fg", "#333333")
            
            # 设置工具栏样式
            style = """
                QToolBar {
                    background-color: %s;
                    border-bottom: 1px solid %s;
                    padding: 2px;
                }
                QToolBar QAction {
                    padding: 4px 8px;
                    color: %s;
                }
                QToolBar QAction:hover {
                    background-color: rgba(0, 120, 212, 0.1);
                }
            """
            self.setStyleSheet(style % (toolbar_bg, border_color, button_fg))
    
    def init_ui(self):
        """初始化UI"""
        # 创建所有操作
        actions = []
        
        # 标题格式
        heading_menu = QMenu("标题", self)
        for i in range(1, 7):
            action = QAction(f"{i}级标题【{'#' * i}】", self)
            action.triggered.connect(lambda checked, level=i: self.apply_heading(level))
            heading_menu.addAction(action)
        heading_action = QAction("标题", self)
        heading_action.setMenu(heading_menu)
        actions.append((heading_action, False))
        
        # 文本样式
        actions.append((None, True))  # 分隔符
        
        bold_action = QAction("粗体", self)
        bold_action.triggered.connect(lambda: self.apply_format("**", "**"))
        actions.append((bold_action, False))
        
        italic_action = QAction("斜体", self)
        italic_action.triggered.connect(lambda: self.apply_format("*", "*"))
        actions.append((italic_action, False))
        
        strikethrough_action = QAction("删除线", self)
        strikethrough_action.triggered.connect(lambda: self.apply_format("~~", "~~"))
        actions.append((strikethrough_action, False))
        
        code_action = QAction("行内代码", self)
        code_action.triggered.connect(lambda: self.apply_format("`", "`"))
        actions.append((code_action, False))
        
        # 列表
        actions.append((None, True))  # 分隔符
        
        ul_action = QAction("无序列表", self)
        ul_action.triggered.connect(lambda: self.apply_list("- "))
        actions.append((ul_action, False))
        
        ol_action = QAction("有序列表", self)
        ol_action.triggered.connect(lambda: self.apply_list("1. "))
        actions.append((ol_action, False))
        
        # 其他格式
        actions.append((None, True))  # 分隔符
        
        quote_action = QAction("引用", self)
        quote_action.triggered.connect(lambda: self.apply_format("> ", ""))
        actions.append((quote_action, False))
        
        code_block_action = QAction("代码块", self)
        code_block_action.triggered.connect(self.apply_code_block)
        actions.append((code_block_action, False))
        
        table_action = QAction("表格", self)
        table_action.triggered.connect(self.apply_table)
        actions.append((table_action, False))
        
        hr_action = QAction("分割线", self)
        hr_action.triggered.connect(self.apply_horizontal_rule)
        actions.append((hr_action, False))
        
        # 链接和图片
        actions.append((None, True))  # 分隔符
        
        link_action = QAction("链接", self)
        link_action.triggered.connect(self.apply_link)
        actions.append((link_action, False))
        
        image_action = QAction("图片", self)
        image_action.triggered.connect(self.apply_image)
        actions.append((image_action, False))
        
        # 添加溢出菜单
        self.overflow_menu = QMenu("更多", self)
        self.overflow_action = QAction("更多", self)
        self.overflow_action.setMenu(self.overflow_menu)
        
        # 存储所有操作
        self.all_actions = actions
        self.overflow_actions = []
        
        # 初始添加所有操作
        self._update_actions()
        
    def _update_actions(self):
        """更新操作，根据空间调整显示"""
        # 清空当前操作
        self.clear()
        self.overflow_menu.clear()
        self.overflow_actions = []
        
        # 首先添加所有操作
        for action, is_separator in self.all_actions:
            if is_separator:
                self.addSeparator()
            else:
                self.addAction(action)
        
        # 添加溢出菜单
        self.addSeparator()
        self.addAction(self.overflow_action)
        
    def resizeEvent(self, event):
        """调整大小事件，处理溢出"""
        super().resizeEvent(event)
        # 这里可以添加更复杂的逻辑来处理溢出
        # 简单起见，我们使用Qt的内置溢出功能
        # 实际实现中可能需要更复杂的逻辑
    
    def apply_heading(self, level):
        """应用标题格式"""
        if not self.parent:
            return
        
        editor = self.parent.editor
        if not editor:
            return
        
        cursor = editor.editor.textCursor()
        if cursor.hasSelection():
            # 选中了文本，为每行添加标题格式
            selected_text = cursor.selectedText()
            lines = selected_text.split('\n')
            formatted_lines = []
            for line in lines:
                # 移除已有的标题格式
                line = line.lstrip('# ')
                # 添加新的标题格式
                formatted_line = '#' * level + ' ' + line
                formatted_lines.append(formatted_line)
            formatted_text = '\n'.join(formatted_lines)
            cursor.insertText(formatted_text)
        else:
            # 没有选中文本，在当前行添加标题格式
            cursor.movePosition(cursor.MoveOperation.StartOfLine)
            # 移除已有的标题格式
            line_text = cursor.block().text()
            line_text = line_text.lstrip('# ')
            # 添加新的标题格式
            formatted_text = '#' * level + ' ' + line_text
            cursor.select(cursor.SelectionType.LineUnderCursor)
            cursor.insertText(formatted_text)
    
    def apply_format(self, prefix, suffix):
        """应用文本格式"""
        if not self.parent:
            return
        
        editor = self.parent.editor
        if not editor:
            return
        
        cursor = editor.editor.textCursor()
        if cursor.hasSelection():
            selected_text = cursor.selectedText()
            # 检查是否已经应用了该格式
            if selected_text.startswith(prefix) and selected_text.endswith(suffix):
                # 移除格式
                formatted_text = selected_text[len(prefix):-len(suffix)]
            else:
                # 添加格式
                formatted_text = prefix + selected_text + suffix
            cursor.insertText(formatted_text)
        else:
            # 没有选中文本，插入格式占位符
            cursor.insertText(prefix + suffix)
            cursor.setPosition(cursor.position() - len(suffix))
    
    def apply_list(self, prefix):
        """应用列表格式"""
        if not self.parent:
            return
        
        editor = self.parent.editor
        if not editor:
            return
        
        cursor = editor.editor.textCursor()
        if cursor.hasSelection():
            # 选中了文本，为每行添加列表格式
            selected_text = cursor.selectedText()
            lines = selected_text.split('\n')
            formatted_lines = []
            for line in lines:
                # 移除已有的列表格式
                line = line.lstrip('-*+1234567890. ')
                # 添加新的列表格式
                formatted_line = prefix + line
                formatted_lines.append(formatted_line)
            formatted_text = '\n'.join(formatted_lines)
            cursor.insertText(formatted_text)
        else:
            # 没有选中文本，在当前行添加列表格式
            cursor.movePosition(cursor.MoveOperation.StartOfLine)
            cursor.insertText(prefix)
    
    def apply_code_block(self):
        """应用代码块格式"""
        if not self.parent:
            return
        
        editor = self.parent.editor
        if not editor:
            return
        
        cursor = editor.editor.textCursor()
        if cursor.hasSelection():
            selected_text = cursor.selectedText()
            # 检查是否已经是代码块
            if selected_text.startswith('```') and selected_text.endswith('```'):
                # 移除代码块格式
                formatted_text = selected_text[3:-3]
            else:
                # 添加代码块格式
                formatted_text = '```python\n' + selected_text + '\n```'
            cursor.insertText(formatted_text)
        else:
            # 没有选中文本，插入代码块占位符
            code_block = '```python\n\n```'
            cursor.insertText(code_block)
            cursor.setPosition(cursor.position() - 4)
    
    def apply_table(self):
        """应用表格格式"""
        if not self.parent:
            return
        
        editor = self.parent.editor
        if not editor:
            return
        
        # 插入一个默认的3列表格
        table = '| 表头1 | 表头2 | 表头3 |\n'
        table += '|:-----|:-----|:-----|\n'
        table += '| 内容1 | 内容2 | 内容3 |\n'
        
        cursor = editor.editor.textCursor()
        cursor.insertText(table)
    
    def apply_horizontal_rule(self):
        """应用分割线"""
        if not self.parent:
            return
        
        editor = self.parent.editor
        if not editor:
            return
        
        cursor = editor.editor.textCursor()
        # 在当前位置插入分割线
        cursor.insertText('\n---\n')
    
    def apply_link(self):
        """应用链接格式"""
        if not self.parent:
            return
        
        editor = self.parent.editor
        if not editor:
            return
        
        cursor = editor.editor.textCursor()
        if cursor.hasSelection():
            selected_text = cursor.selectedText()
            # 添加链接格式
            formatted_text = f'[{selected_text}](url "标题")'
            cursor.insertText(formatted_text)
        else:
            # 没有选中文本，插入链接占位符
            link = '[链接文本](url "标题")'
            cursor.insertText(link)
    
    def apply_image(self):
        """应用图片格式"""
        if not self.parent:
            return
        
        editor = self.parent.editor
        if not editor:
            return
        
        cursor = editor.editor.textCursor()
        # 插入图片占位符
        image = '![alt](url "标题")'
        cursor.insertText(image)
