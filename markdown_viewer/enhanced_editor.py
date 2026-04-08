#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强编辑器模块
"""

from PyQt6.QtWidgets import QTextEdit, QWidget, QHBoxLayout, QVBoxLayout, QMenu
from PyQt6.QtCore import Qt, pyqtSignal, QRect, QTimer
from PyQt6.QtGui import (
    QTextCursor,
    QFont,
    QPainter,
    QColor,
    QTextFormat,
    QTextCharFormat,
    QTextDocument,
)
import re


class LineNumberArea(QWidget):
    """行号区域"""

    def __init__(self, editor):
        super().__init__(editor)
        self.code_editor = editor

    def sizeHint(self):
        return QRect(0, 0, self.code_editor.line_number_area_width(), 0).size()

    def paintEvent(self, event):
        self.code_editor.line_number_area_paint_event(event)


from PyQt6.QtWidgets import QMenu

class EnhancedTextEdit(QTextEdit):
    """增强文本编辑器"""

    cursorPositionChanged = pyqtSignal(int, int)
    textChanged = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.line_number_area = LineNumberArea(self)
        # 初始化主题属性，避免在 set_theme 调用前访问出错
        self.theme = {
            "editor_line": "#f0f0f0",
            "preview_link": "#0066cc"
        }

        self.cursorPositionChanged.connect(self.update_line_number_area)
        self.textChanged.connect(self.update_line_number_area)
        self.verticalScrollBar().valueChanged.connect(self.update_line_number_area)

        self.setLineWrapMode(QTextEdit.LineWrapMode.NoWrap)
        self.setup_default_style()
        
        # 启用自定义右键菜单
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)

    def setup_default_style(self):
        """设置默认样式"""
        font = QFont("Consolas", 11)
        font.setStyleHint(QFont.StyleHint.Monospace)
        self.setFont(font)

    def set_theme(self, theme):
        """设置主题"""
        # 编辑界面不需要支持主题，使用固定的浅色背景和深色文字
        self.theme = theme
        # 固定编辑界面的字体和颜色
        font_family = 'Consolas'
        font_size = 11
        font = QFont(font_family, font_size)
        font.setStyleHint(QFont.StyleHint.Monospace)
        font.setWeight(QFont.Weight.Normal)
        
        self.setFont(font)
        # 设置固定的背景和文字颜色
        self.setStyleSheet("""
            QTextEdit {
                background-color: #ffffff;
                color: #333333;
                border: none;
            }
        """)
        self.update_line_number_area()

    def line_number_area_width(self):
        """获取行号区域宽度"""
        digits = 1
        max_num = max(1, self.document().blockCount())
        while max_num >= 10:
            max_num //= 10
            digits += 1

        space = 10 + self.fontMetrics().horizontalAdvance("9") * digits
        return space

    def update_line_number_area(self, rect=None, dy=None):
        """更新行号区域"""
        if rect is not None and hasattr(rect, "x"):
            self.line_number_area.scroll(rect.x(), rect.y())
        elif dy is not None:
            self.line_number_area.scroll(0, dy)
        else:
            self.line_number_area.update()

        self.setViewportMargins(self.line_number_area_width(), 0, 0, 0)

    def resizeEvent(self, event):
        """调整大小事件"""
        super().resizeEvent(event)
        cr = self.contentsRect()
        self.line_number_area.setGeometry(
            QRect(cr.left(), cr.top(), self.line_number_area_width(), cr.height())
        )

    def line_number_area_paint_event(self, event):
        """绘制行号"""
        painter = QPainter(self.line_number_area)
        painter.fillRect(event.rect(), QColor(self.theme.get("editor_line", "#f0f0f0")))

        block = self.document().begin()
        block_number = 1

        # 获取字体高度，用于计算行间距
        font_height = self.fontMetrics().height()

        # 遍历所有文本块
        while block.isValid():
            # 获取当前块的顶部位置
            top = (
                self.document()
                .findBlock(block.position())
                .layout()
                .boundingRect()
                .top()
            )

            if block == self.textCursor().block():
                painter.setPen(QColor(self.theme.get("preview_link", "#0066cc")))
                font = painter.font()
                font.setBold(True)
                painter.setFont(font)
            else:
                painter.setPen(QColor(self.theme.get("editor_fg", "#333333")))
                font = painter.font()
                font.setBold(False)
                painter.setFont(font)

            # 确保行号之间有足够的间距
            rect = QRect(
                0, int(top), self.line_number_area.width(), font_height
            )
            painter.drawText(rect, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, str(block_number))

            block = block.next()
            block_number += 1

    def get_cursor_position(self):
        """获取光标位置（行，列）"""
        cursor = self.textCursor()
        return cursor.blockNumber() + 1, cursor.columnNumber() + 1

    def get_line_count(self):
        """获取行数"""
        return self.document().blockCount()

    def get_char_count(self):
        """获取字符数"""
        return len(self.toPlainText())

    def get_word_count(self):
        """获取单词数"""
        text = self.toPlainText()
        return len(text.split())

    def find_text(self, text, case_sensitive=False, whole_words=False, regex=False, forward=True):
        """查找文本
        
        Args:
            text: 要查找的文本
            case_sensitive: 是否区分大小写
            whole_words: 是否全词匹配
            regex: 是否使用正则表达式
            forward: 是否向前查找（False 表示向后查找）
        """
        if not text:
            return False
            
        # 首先计算所有匹配项
        content = self.toPlainText()
        matches = []
        
        if regex:
            # 正则表达式查找
            import re
            pattern = re.compile(text, re.IGNORECASE if not case_sensitive else 0)
            matches = list(pattern.finditer(content))
        else:
            # 普通文本查找
            import re
            # 构建正则表达式模式
            pattern_text = re.escape(text)
            if whole_words:
                pattern_text = r'\b' + pattern_text + r'\b'
            flags = re.IGNORECASE if not case_sensitive else 0
            pattern = re.compile(pattern_text, flags)
            matches = list(pattern.finditer(content))
        
        total_count = len(matches)
        if total_count == 0:
            # 没有找到匹配项
            parent = self.parent()
            while parent:
                if hasattr(parent, 'parent_window') and hasattr(parent.parent_window, 'status_label'):
                    parent.parent_window.status_label.setText("未找到匹配项")
                    parent.parent_window.status_label.repaint()
                    break
                parent = parent.parent()
            return False
        
        # 执行实际查找
        found = False
        current_count = 0
        current_pos = self.textCursor().position()
        
        if forward:
            # 查找当前位置之后的第一个匹配
            for i, match in enumerate(matches):
                if match.start() >= current_pos:
                    # 移动光标到匹配位置
                    cursor = self.textCursor()
                    cursor.setPosition(match.start())
                    cursor.setPosition(match.end(), QTextCursor.MoveMode.KeepAnchor)
                    self.setTextCursor(cursor)
                    found = True
                    current_count = i + 1
                    break
            
            # 如果到末尾了，循环到开头
            if not found:
                match = matches[0]
                cursor = self.textCursor()
                cursor.setPosition(match.start())
                cursor.setPosition(match.end(), QTextCursor.MoveMode.KeepAnchor)
                self.setTextCursor(cursor)
                found = True
                current_count = 1
        else:
            # 查找当前位置之前的第一个匹配
            for i in range(len(matches) - 1, -1, -1):
                match = matches[i]
                if match.start() <= current_pos:
                    # 移动光标到匹配位置
                    cursor = self.textCursor()
                    cursor.setPosition(match.start())
                    cursor.setPosition(match.end(), QTextCursor.MoveMode.KeepAnchor)
                    self.setTextCursor(cursor)
                    found = True
                    current_count = i + 1
                    break
            
            # 如果到开头了，循环到末尾
            if not found:
                match = matches[-1]
                cursor = self.textCursor()
                cursor.setPosition(match.start())
                cursor.setPosition(match.end(), QTextCursor.MoveMode.KeepAnchor)
                self.setTextCursor(cursor)
                found = True
                current_count = total_count
        
        if found:
            # 滚动到找到的位置，使其居中显示
            self.center_cursor()
            
            # 显示查找结果
            status_text = f"{current_count} / {total_count}"
            print(status_text)
            
            # 更新状态栏显示
            parent = self.parent()
            while parent:
                if hasattr(parent, 'parent_window') and hasattr(parent.parent_window, 'status_label'):
                    parent.parent_window.status_label.setText(status_text)
                    # 确保状态栏更新
                    parent.parent_window.status_label.repaint()
                    break
                parent = parent.parent()
            
            # 确保焦点在编辑器上
            self.setFocus()
        
        return found
    
    def center_cursor(self):
        """将光标位置居中显示"""
        cursor = self.textCursor()
        # 获取光标所在行的矩形
        cursor_rect = self.cursorRect(cursor)
        # 获取编辑器可见区域
        viewport_rect = self.viewport().rect()
        
        # 计算垂直滚动位置，使光标居中
        vertical_scroll = cursor_rect.center().y() - viewport_rect.height() / 2
        # 确保滚动位置在有效范围内
        vertical_scroll = max(0, min(vertical_scroll, self.verticalScrollBar().maximum()))
        self.verticalScrollBar().setValue(int(vertical_scroll))
        
        # 计算水平滚动位置，使光标居中
        # 为了确保文本不被挡住，我们需要考虑光标所在行的长度
        # 获取当前行的文本
        cursor.select(QTextCursor.SelectionType.LineUnderCursor)
        line_text = cursor.selectedText()
        cursor.clearSelection()
        
        # 计算当前行的宽度
        font_metrics = self.fontMetrics()
        line_width = font_metrics.horizontalAdvance(line_text)
        
        # 计算水平滚动位置，确保整行文本都能看到
        if line_width > viewport_rect.width():
            # 如果行很长，确保光标位置在可见范围内
            horizontal_scroll = cursor_rect.x() - viewport_rect.width() / 4
        else:
            # 如果行较短，直接居中
            horizontal_scroll = cursor_rect.center().x() - viewport_rect.width() / 2
        
        # 确保滚动位置在有效范围内
        horizontal_scroll = max(0, min(horizontal_scroll, self.horizontalScrollBar().maximum()))
        self.horizontalScrollBar().setValue(int(horizontal_scroll))
        
        # 确保编辑器获得焦点
        self.setFocus()

    def replace_text(
        self, find_text, replace_text, case_sensitive=False, whole_words=False
    ):
        """替换文本"""
        if not find_text:
            return False
            
        flags = QTextDocument.FindFlag(0)
        if case_sensitive:
            flags |= QTextDocument.FindFlag.FindCaseSensitively
        if whole_words:
            flags |= QTextDocument.FindFlag.FindWholeWords

        # 先查找文本
        found = self.find(find_text, flags)
        
        if found:
            # 替换选中的文本
            cursor = self.textCursor()
            cursor.insertText(replace_text)
            self.setTextCursor(cursor)
            return True

        return False

    def replace_all(
        self, find_text, replace_text, case_sensitive=False, whole_words=False
    ):
        """替换所有"""
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.Start)

        flags = QTextDocument.FindFlag(0)
        if case_sensitive:
            flags |= QTextDocument.FindFlag.FindCaseSensitively
        if whole_words:
            flags |= QTextDocument.FindFlag.FindWholeWords

        count = 0
        while True:
            cursor = self.document().find(find_text, cursor, flags)
            if not cursor.hasSelection():
                break

            cursor.insertText(replace_text)
            count += 1

        return count

    def comment_selected_lines(self):
        """注释选中行"""
        cursor = self.textCursor()

        if not cursor.hasSelection():
            return

        start_pos = cursor.selectionStart()
        end_pos = cursor.selectionEnd()

        cursor.setPosition(start_pos)
        cursor.movePosition(QTextCursor.MoveOperation.StartOfBlock)

        new_start = cursor.position()

        cursor.setPosition(end_pos)
        cursor.movePosition(QTextCursor.MoveOperation.StartOfBlock)
        new_end = cursor.position()

        cursor.setPosition(new_start)
        cursor.setPosition(new_end, QTextCursor.MoveMode.KeepAnchor)

        selected_text = cursor.selectedText()

        lines = selected_text.split("\n")
        commented_lines = []

        for line in lines:
            if line.strip().startswith("//"):
                commented_lines.append(line[2:])
            elif line.strip().startswith("#"):
                commented_lines.append(line[line.index("#") + 1 :])
            else:
                commented_lines.append("// " + line)

        new_text = "\n".join(commented_lines)
        cursor.insertText(new_text)

    def move_line_up(self):
        """上移行"""
        cursor = self.textCursor()
        if not cursor.hasSelection():
            cursor.select(QTextCursor.SelectionType.BlockUnderCursor)

        start = cursor.selectionStart()
        end = cursor.selectionEnd()

        cursor.setPosition(start)
        cursor.movePosition(QTextCursor.MoveOperation.StartOfBlock)
        start_of_line = cursor.position()

        cursor.setPosition(end)
        if cursor.atBlockStart():
            cursor.movePosition(QTextCursor.MoveOperation.PreviousBlock)

        cursor.movePosition(QTextCursor.MoveOperation.StartOfBlock)

        if cursor.position() == start_of_line:
            return

        cursor.select(QTextCursor.SelectionType.BlockUnderCursor)
        line_text = cursor.selectedText()

        cursor.removeSelectedText()
        cursor.deleteChar()

        cursor.setPosition(cursor.position())
        cursor.movePosition(QTextCursor.MoveOperation.PreviousBlock)
        cursor.movePosition(QTextCursor.MoveOperation.StartOfBlock)

        if line_text.endswith("\u2029"):
            line_text = line_text[:-1]
        cursor.insertText(line_text + "\n")

    def move_line_down(self):
        """下移行"""
        cursor = self.textCursor()
        if not cursor.hasSelection():
            cursor.select(QTextCursor.SelectionType.BlockUnderCursor)

        start = cursor.selectionStart()
        end = cursor.selectionEnd()

        cursor.setPosition(end)
        if not cursor.atBlockStart():
            cursor.movePosition(QTextCursor.MoveOperation.EndOfBlock)

        if cursor.atEnd():
            return

        cursor.movePosition(QTextCursor.MoveOperation.NextBlock)
        cursor.movePosition(QTextCursor.MoveOperation.StartOfBlock)

        cursor.select(QTextCursor.SelectionType.BlockUnderCursor)
        line_text = cursor.selectedText()

        cursor.removeSelectedText()

        if cursor.atEnd():
            cursor.insertText("\n")

        cursor.setPosition(start)
        cursor.movePosition(QTextCursor.MoveOperation.StartOfBlock)

        if line_text.endswith("\u2029"):
            line_text = line_text[:-1]
        cursor.insertText(line_text + "\n")

        cursor.setPosition(cursor.position() - len(line_text) - 1)
        cursor.movePosition(
            QTextCursor.MoveOperation.EndOfBlock, QTextCursor.MoveMode.KeepAnchor
        )

    def apply_heading(self, level):
        """应用标题格式"""
        cursor = self.textCursor()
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
        cursor = self.textCursor()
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
        cursor = self.textCursor()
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
        cursor = self.textCursor()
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
        # 插入一个默认的3列表格
        table = '| 表头1 | 表头2 | 表头3 |\n'
        table += '|:-----|:-----|:-----|\n'
        table += '| 内容1 | 内容2 | 内容3 |\n'
        
        cursor = self.textCursor()
        cursor.insertText(table)

    def apply_horizontal_rule(self):
        """应用分割线"""
        cursor = self.textCursor()
        # 在当前位置插入分割线
        cursor.insertText('\n---\n')

    def apply_link(self):
        """应用链接格式"""
        cursor = self.textCursor()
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
        cursor = self.textCursor()
        # 插入图片占位符
        image = '![alt](url "标题")'
        cursor.insertText(image)
    
    def show_context_menu(self, position):
        """显示中文右键菜单"""
        menu = QMenu(self)
        
        # 基本编辑操作
        undo_action = menu.addAction("撤销")
        undo_action.triggered.connect(self.undo)
        
        redo_action = menu.addAction("重做")
        redo_action.triggered.connect(self.redo)
        
        menu.addSeparator()
        
        cut_action = menu.addAction("剪切")
        cut_action.triggered.connect(self.cut)
        
        copy_action = menu.addAction("复制")
        copy_action.triggered.connect(self.copy)
        
        paste_action = menu.addAction("粘贴")
        paste_action.triggered.connect(self.paste)
        
        delete_action = menu.addAction("删除")
        delete_action.triggered.connect(self.clear)
        
        menu.addSeparator()
        
        select_all_action = menu.addAction("全选")
        select_all_action.triggered.connect(self.selectAll)
        
        menu.addSeparator()
        
        # 查找替换
        find_action = menu.addAction("查找...")
        find_action.triggered.connect(self.show_find_dialog)
        
        replace_action = menu.addAction("替换...")
        replace_action.triggered.connect(self.show_replace_dialog)
        
        menu.addSeparator()
        
        # Markdown格式
        md_menu = menu.addMenu("Markdown格式")
        
        # 标题
        heading_menu = md_menu.addMenu("标题")
        for i in range(1, 7):
            action = heading_menu.addAction(f"{i}级标题【{'#' * i}】")
            action.triggered.connect(lambda checked, level=i: self.apply_heading(level))
        
        # 文本样式
        md_menu.addSeparator()
        
        bold_action = md_menu.addAction("粗体【**】")
        bold_action.triggered.connect(lambda: self.apply_format("**", "**"))
        
        italic_action = md_menu.addAction("斜体【*】")
        italic_action.triggered.connect(lambda: self.apply_format("*", "*"))
        
        strikethrough_action = md_menu.addAction("删除线【~~】")
        strikethrough_action.triggered.connect(lambda: self.apply_format("~~", "~~"))
        
        code_action = md_menu.addAction("行内代码【`】")
        code_action.triggered.connect(lambda: self.apply_format("`", "`"))
        
        # 列表
        md_menu.addSeparator()
        
        ul_action = md_menu.addAction("无序列表【-】")
        ul_action.triggered.connect(lambda: self.apply_list("- "))
        
        ol_action = md_menu.addAction("有序列表【1.】")
        ol_action.triggered.connect(lambda: self.apply_list("1. "))
        
        # 其他格式
        md_menu.addSeparator()
        
        quote_action = md_menu.addAction("引用【>】")
        quote_action.triggered.connect(lambda: self.apply_format("> ", ""))
        
        code_block_action = md_menu.addAction("代码块【```】")
        code_block_action.triggered.connect(self.apply_code_block)
        
        table_action = md_menu.addAction("表格")
        table_action.triggered.connect(self.apply_table)
        
        hr_action = md_menu.addAction("分割线【---】")
        hr_action.triggered.connect(self.apply_horizontal_rule)
        
        # 链接和图片
        md_menu.addSeparator()
        
        link_action = md_menu.addAction("链接")
        link_action.triggered.connect(self.apply_link)
        
        image_action = md_menu.addAction("图片")
        image_action.triggered.connect(self.apply_image)
        
        menu.addSeparator()
        
        # 代码编辑功能
        comment_action = menu.addAction("注释/取消注释")
        comment_action.triggered.connect(self.comment_selected_lines)
        
        menu.exec(self.mapToGlobal(position))
    
    def show_find_dialog(self):
        """显示查找对话框"""
        # 触发父窗口的查找替换对话框
        parent = self.parent()
        while parent:
            if hasattr(parent, 'parent_window') and hasattr(parent.parent_window, 'show_find_replace'):
                parent.parent_window.show_find_replace()
                break
            parent = parent.parent()
    
    def show_replace_dialog(self):
        """显示替换对话框"""
        # 触发父窗口的查找替换对话框
        parent = self.parent()
        while parent:
            if hasattr(parent, 'parent_window') and hasattr(parent.parent_window, 'show_find_replace'):
                parent.parent_window.show_find_replace()
                break
            parent = parent.parent()


class EnhancedEditor(QWidget):
    """增强编辑器组件（包含工具栏和文本编辑器）"""

    textChanged = pyqtSignal()
    cursorPositionChanged = pyqtSignal(int, int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.editor = EnhancedTextEdit(self)
        self.init_ui()
        self.connect_signals()

    def init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.editor)

    def connect_signals(self):
        """连接信号"""
        self.editor.textChanged.connect(self.textChanged.emit)
        self.editor.cursorPositionChanged.connect(self.cursorPositionChanged.emit)

    def setPlainText(self, text):
        """设置纯文本"""
        self.editor.setPlainText(text)

    def toPlainText(self):
        """获取纯文本"""
        return self.editor.toPlainText()

    def set_theme(self, theme):
        """设置主题"""
        self.editor.set_theme(theme)

    def get_cursor_position(self):
        """获取光标位置"""
        return self.editor.get_cursor_position()

    def get_line_count(self):
        """获取行数"""
        return self.editor.get_line_count()

    def get_char_count(self):
        """获取字符数"""
        return self.editor.get_char_count()

    def get_word_count(self):
        """获取单词数"""
        return self.editor.get_word_count()

    def find_text(self, text, case_sensitive=False, whole_words=False, regex=False, forward=True):
        """查找文本"""
        return self.editor.find_text(text, case_sensitive, whole_words, regex, forward)

    def replace_text(
        self, find_text, replace_text, case_sensitive=False, whole_words=False
    ):
        """替换文本"""
        return self.editor.replace_text(
            find_text, replace_text, case_sensitive, whole_words
        )

    def replace_all(
        self, find_text, replace_text, case_sensitive=False, whole_words=False
    ):
        """替换所有"""
        return self.editor.replace_all(
            find_text, replace_text, case_sensitive, whole_words
        )

    def comment_selected_lines(self):
        """注释选中行"""
        self.editor.comment_selected_lines()

    def move_line_up(self):
        """上移行"""
        self.editor.move_line_up()

    def move_line_down(self):
        """下移行"""
        self.editor.move_line_down()

    def setFont(self, font):
        """设置字体"""
        self.editor.setFont(font)

    def focusEditor(self):
        """聚焦编辑器"""
        self.editor.setFocus()
    
    def setAcceptDrops(self, accept):
        """设置是否接受拖放事件"""
        super().setAcceptDrops(accept)
        self.editor.setAcceptDrops(accept)
