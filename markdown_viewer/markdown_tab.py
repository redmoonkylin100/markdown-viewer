#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Markdown标签页模块
"""

import os
from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QTabWidget,
    QSplitter,
    QApplication,
    QFrame,
    QPushButton,
    QMenu,
    QTabBar,
)
from PyQt6.QtGui import QAction, QPainter
from PyQt6.QtCore import Qt, pyqtSignal, QTimer, QUrl, QRect
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import QWebEngineSettings


class CustomTabBar(QTabBar):
    """自定义TabBar，设置固定标签宽度"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        # 启用关闭按钮
        self.setTabsClosable(True)
        # 启用标签栏滚动
        self.setExpanding(False)
        # 用于实现悬停延迟显示工具提示的定时器
        self.hover_timer = QTimer(self)
        self.hover_timer.setSingleShot(True)
        self.hover_timer.timeout.connect(self.show_tooltip)
        self.current_hover_index = -1
    
    def tabSizeHint(self, index):
        """设置标签大小"""
        size = super().tabSizeHint(index)
        size.setWidth(180)  # 增加宽度以确保有足够空间显示关闭按钮
        return size
    
    def mousePressEvent(self, event):
        """鼠标按下事件，处理关闭按钮点击"""
        try:
            # 检查是否点击了关闭按钮
            pos = event.position().toPoint()
            # 直接调用父类的鼠标按下事件处理，让父类处理关闭按钮点击
            super().mousePressEvent(event)
        except Exception as e:
            print(f"CustomTabBar mousePressEvent error: {e}")
            # 调用父类的鼠标按下事件处理
            super().mousePressEvent(event)
    
    def mouseMoveEvent(self, event):
        """鼠标移动事件，用于实现延迟显示标签完整名称"""
        # 获取当前鼠标所在的标签索引
        index = self.tabAt(event.position().toPoint())
        
        # 如果鼠标移动到了不同的标签
        if index != self.current_hover_index:
            # 停止之前的定时器
            self.hover_timer.stop()
            # 更新当前悬停的标签索引
            self.current_hover_index = index
            
            if index >= 0:
                # 启动定时器，1秒后显示工具提示
                self.hover_timer.start(1000)
            else:
                # 鼠标不在标签上，清除工具提示
                self.setToolTip("")
        
        # 调用父类的鼠标事件处理
        super().mouseMoveEvent(event)
    
    def leaveEvent(self, event):
        """鼠标离开事件，清除悬停状态"""
        self.hover_timer.stop()
        self.current_hover_index = -1
        self.setToolTip("")
        super().leaveEvent(event)
    
    def show_tooltip(self):
        """显示标签的完整名称"""
        if self.current_hover_index >= 0:
            full_text = self.tabText(self.current_hover_index)
            self.setToolTip(full_text)
    
    def wheelEvent(self, event):
        """处理鼠标滚轮事件，用于滚动标签"""
        # 直接调用父类的wheelEvent方法，使用默认的滚动行为
        super().wheelEvent(event)
        # 阻止事件向上传递
        event.accept()

from enhanced_editor import EnhancedEditor
from markdown_renderer import renderer
from theme_manager import theme_manager
from config_manager import config_manager
from edit import EditToolbar


class MarkdownTab(QWidget):
    """单个Markdown标签页组件"""

    contentChanged = pyqtSignal()
    cursorPositionChanged = pyqtSignal(int, int)
    titleChanged = pyqtSignal(str)

    def __init__(self, parent=None, file_path=None, url=None):
        try:
            super().__init__(parent)
            self.parent_widget = parent
            # 查找主窗口
            self.parent_window = None
            p = parent
            while p:
                if hasattr(p, 'new_web_tab'):
                    self.parent_window = p
                    break
                p = p.parent()
            self.current_file = file_path
            self.current_url = url
            self.zoom_level = 100
            self.is_editing = False
            self.is_modified = False
            self._render_count = 0
            self._content_cache = {}
            
            # 同步控制
            self._sync_enabled = True
            self._is_syncing = False
            self._last_sync_line = 0
            self._edit_start_line = 0
            self._has_edit_changes = False
            
            # 导航控制
            self._is_loading = False
            
            self.init_ui()
            self.init_auto_save()
            self.apply_theme(theme_manager.current_theme)

            # 创建WebChannel来连接JavaScript和Python
            try:
                from PyQt6.QtWebChannel import QWebChannel
                channel = QWebChannel()
                channel.registerObject('pywebchannel', self)
                self.preview.page().setWebChannel(channel)
            except Exception as e:
                print(f"创建WebChannel失败: {e}")
            
            # 为预览窗口设置链接点击处理
            try:
                self.preview.page().navigationRequested.connect(self.handle_navigation_request)
            except Exception as e:
                print(f"设置导航请求处理失败: {e}")

            if url:
                try:
                    self.load_url(url)
                except Exception as e:
                    print(f"加载URL失败: {e}")
            elif file_path and os.path.exists(file_path):
                try:
                    self.load_file(file_path)
                except Exception as e:
                    print(f"加载文件失败: {e}")
        except Exception as e:
            print(f"MarkdownTab初始化失败: {e}")

    def init_ui(self):
        """初始化UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 启用拖放功能
        self.setAcceptDrops(True)

        self.splitter = QSplitter(Qt.Orientation.Horizontal)

        # 创建编辑面板容器
        self.editor_container = QWidget()
        editor_container_layout = QVBoxLayout(self.editor_container)
        editor_container_layout.setContentsMargins(0, 0, 0, 0)
        editor_container_layout.setSpacing(0)
        
        # 添加编辑工具栏
        self.edit_toolbar = EditToolbar(self)
        editor_container_layout.addWidget(self.edit_toolbar)
        
        # 添加编辑器
        self.editor = EnhancedEditor()
        self.editor.textChanged.connect(self.on_text_changed)
        # 监听编辑界面的滚动事件
        self.editor.editor.verticalScrollBar().valueChanged.connect(self.sync_preview_scroll)
        # 监听光标位置变化，用于行级同步
        self.editor.editor.cursorPositionChanged.connect(self.on_editor_cursor_changed)
        # 启用拖放功能
        self.editor.setAcceptDrops(True)
        self.editor.dragEnterEvent = self.dragEnterEvent
        self.editor.dragMoveEvent = self.dragMoveEvent
        self.editor.dragDropEvent = self.dropEvent
        
        editor_container_layout.addWidget(self.editor, 1)
        
        # 创建编辑面板边缘的浮动刷新按钮
        self.create_floating_refresh_button()

        self.preview = QWebEngineView()
        self.preview.setMinimumWidth(300)
        # 启用右键菜单
        self.preview.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.preview.customContextMenuRequested.connect(self.show_web_context_menu)
        # 启用拖放功能
        self.preview.setAcceptDrops(True)
        self.preview.dragEnterEvent = self.dragEnterEvent
        self.preview.dragMoveEvent = self.dragMoveEvent
        self.preview.dropEvent = self.dropEvent
        # 监听预览界面的滚动事件
        self.preview.page().loadFinished.connect(self.setup_preview_scroll_listener)

        settings = self.preview.settings()
        settings.setAttribute(
            QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, True
        )
        settings.setAttribute(
            QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True
        )

        # 创建预览容器
        self.preview_container = QWidget()
        self.preview_container.setStyleSheet("background: transparent;")
        preview_layout = QVBoxLayout(self.preview_container)
        preview_layout.setContentsMargins(0, 0, 0, 0)
        preview_layout.setSpacing(0)

        # 创建网页导航按钮容器
        self.nav_buttons = QWidget()
        self.nav_buttons.setFixedHeight(30)
        self.nav_buttons.setStyleSheet("background: transparent;")
        nav_layout = QHBoxLayout(self.nav_buttons)
        nav_layout.setContentsMargins(10, 0, 10, 0)
        nav_layout.setSpacing(5)

        # 首页按钮
        self.btn_home = QPushButton("⌂")
        self.btn_home.setFixedSize(28, 28)
        self.btn_home.setStyleSheet("""
            QPushButton {
                background-color: rgba(60, 60, 60, 0.3);
                color: white;
                border: none;
                border-radius: 4px;
                font-size: 14px;
                padding: 4px;
                opacity: 0.3;
            }
            QPushButton:hover {
                background-color: #0078d4;
                opacity: 1.0;
            }
            QPushButton:pressed {
                background-color: #005a9e;
            }
            QPushButton:disabled {
                opacity: 0.1;
            }
        """)
        self.btn_home.clicked.connect(self.go_home)
        
        # 后退按钮
        self.btn_back = QPushButton("←")
        self.btn_back.setFixedSize(28, 28)
        self.btn_back.setStyleSheet(self.btn_home.styleSheet())
        self.btn_back.clicked.connect(self.preview.back)
        self.btn_back.setEnabled(False)  # 初始状态禁用

        # 前进按钮
        self.btn_forward = QPushButton("→")
        self.btn_forward.setFixedSize(28, 28)
        self.btn_forward.setStyleSheet(self.btn_home.styleSheet())
        self.btn_forward.clicked.connect(self.preview.forward)
        self.btn_forward.setEnabled(False)  # 初始状态禁用

        # 刷新按钮
        self.btn_refresh = QPushButton("⟳")
        self.btn_refresh.setFixedSize(28, 28)
        self.btn_refresh.setStyleSheet(self.btn_home.styleSheet())
        self.btn_refresh.clicked.connect(self.on_refresh_clicked)

        nav_layout.addWidget(self.btn_home)
        nav_layout.addWidget(self.btn_back)
        nav_layout.addWidget(self.btn_forward)
        nav_layout.addWidget(self.btn_refresh)
        nav_layout.addStretch(1)

        # 定期检查历史记录状态
        self.history_check_timer = QTimer(self)
        self.history_check_timer.timeout.connect(self.update_nav_buttons)
        self.history_check_timer.start(1000)  # 每秒检查一次

        # 创建滚动按钮容器，鼠标靠近时显示
        self.scroll_buttons = QWidget()
        self.scroll_buttons.setFixedSize(36, 70)
        self.scroll_buttons.setStyleSheet("background: transparent;")
        scroll_layout = QVBoxLayout(self.scroll_buttons)
        scroll_layout.setSpacing(4)
        scroll_layout.setContentsMargins(4, 10, 4, 10)

        # 增大按钮尺寸，扩大响应范围
        self.btn_scroll_top = QPushButton("▲")
        self.btn_scroll_top.setFixedSize(28, 28)
        self.btn_scroll_top.setStyleSheet("""
            QPushButton {
                background-color: rgba(60, 60, 60, 0.3);
                color: white;
                border: none;
                border-radius: 4px;
                font-size: 12px;
                padding: 4px;
                opacity: 0.3;
            }
            QPushButton:hover {
                background-color: #0078d4;
                opacity: 1.0;
            }
            QPushButton:pressed {
                background-color: #005a9e;
            }
        """)
        self.btn_scroll_top.clicked.connect(self.scroll_to_top)

        self.btn_scroll_bottom = QPushButton("▼")
        self.btn_scroll_bottom.setFixedSize(28, 28)
        self.btn_scroll_bottom.setStyleSheet(self.btn_scroll_top.styleSheet())
        self.btn_scroll_bottom.clicked.connect(self.scroll_to_bottom)

        scroll_layout.addWidget(self.btn_scroll_top)
        scroll_layout.addWidget(self.btn_scroll_bottom)

        # 创建预览内容容器
        preview_inner = QWidget()
        preview_inner.setObjectName("preview_inner")
        preview_inner_layout = QHBoxLayout(preview_inner)
        preview_inner_layout.setContentsMargins(0, 0, 0, 0)
        preview_inner_layout.setSpacing(0)

        # 预览视图
        preview_view = QWidget()
        preview_view_layout = QVBoxLayout(preview_view)
        preview_view_layout.setContentsMargins(0, 0, 0, 0)
        preview_view_layout.addWidget(self.preview)

        # 将滚动按钮放在右侧滑块的紧挨着的左侧
        preview_inner_layout.addWidget(preview_view, 1)
        preview_inner_layout.addWidget(self.scroll_buttons)

        # 将导航按钮和预览内容添加到主布局
        preview_layout.addWidget(self.nav_buttons)
        preview_layout.addWidget(preview_inner, 1)

        self.splitter.addWidget(self.editor_container)
        self.splitter.addWidget(self.preview_container)
        self.splitter.setStretchFactor(0, 1)
        self.splitter.setStretchFactor(1, 1)

        layout.addWidget(self.splitter)

        self.current_highlight_line = None
        self._last_preview_scroll = 0

    def init_auto_save(self):
        """初始化自动保存"""
        self.auto_save_timer = QTimer()
        self.auto_save_timer.timeout.connect(self.auto_save)

    def on_text_changed(self):
        """文本改变事件"""
        self.is_modified = True
        self.contentChanged.emit()

        # 立即触发预览刷新
        self.trigger_preview_refresh()

        if self.auto_save_timer.isActive():
            self.auto_save_timer.stop()

        interval = 30000
        self.auto_save_timer.start(interval)
        
        self.on_cursor_changed()

    def trigger_preview_refresh(self):
        """触发预览刷新"""
        # 使用QTimer.singleShot来确保在UI更新后执行渲染
        QTimer.singleShot(80, self.render_preview)

    def create_floating_refresh_button(self):
        """创建编辑面板边缘的浮动刷新按钮"""
        # 创建一个容器来放置按钮
        self.floating_btn_container = QWidget()
        self.floating_btn_container.setFixedSize(40, 40)
        self.floating_btn_container.setWindowFlags(Qt.WindowType.ToolTip | Qt.WindowType.FramelessWindowHint)
        self.floating_btn_container.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        # 创建按钮
        self.floating_refresh_btn = QPushButton("⟳")
        self.floating_refresh_btn.setFixedSize(36, 36)
        self.floating_refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.floating_refresh_btn.setToolTip("手动刷新预览")
        self.floating_refresh_btn.clicked.connect(self.on_floating_refresh_clicked)
        
        # 设置样式
        theme = theme_manager.get_theme(theme_manager.current_theme)
        btn_bg = theme.get("button_bg", "#e0e0e0")
        btn_fg = theme.get("button_fg", "#333333")
        self.floating_refresh_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {btn_bg};
                color: {btn_fg};
                border: 1px solid #ccc;
                border-radius: 18px;
                font-size: 18px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: #0078d4;
                color: white;
                border-color: #0078d4;
            }}
        """)
        
        # 布局
        btn_layout = QVBoxLayout(self.floating_btn_container)
        btn_layout.setContentsMargins(2, 2, 2, 2)
        btn_layout.addWidget(self.floating_refresh_btn)
        self.floating_btn_container.hide()

    def show_floating_refresh_button(self):
        """显示浮动刷新按钮"""
        if hasattr(self, 'floating_btn_container') and self.floating_btn_container:
            # 获取编辑器的绝对位置
            editor_rect = self.editor.geometry()
            global_pos = self.editor.mapToGlobal(editor_rect.topRight())
            # 将按钮容器定位到编辑器右侧边缘
            self.floating_btn_container.move(global_pos.x() + 2, global_pos.y() + 60)
            self.floating_btn_container.show()

    def hide_floating_refresh_button(self):
        """隐藏浮动刷新按钮"""
        if hasattr(self, 'floating_btn_container') and self.floating_btn_container:
            self.floating_btn_container.hide()

    def on_floating_refresh_clicked(self):
        """浮动刷新按钮点击事件"""
        # 隐藏按钮
        self.hide_floating_refresh_button()
        # 重新渲染预览
        self.render_preview()
        # 记录当前编辑开始行
        cursor = self.editor.editor.textCursor()
        self._edit_start_line = cursor.blockNumber() + 1
        # 同步预览并高亮编辑位置
        QTimer.singleShot(100, self.highlight_edit_location)

    def highlight_edit_location(self):
        """在预览中高亮显示编辑位置"""
        current_line = self._edit_start_line
        script = f"""
        (function() {{
            // 查找预览中对应的行
            var lines = document.querySelectorAll('p, h1, h2, h3, h4, h5, h6, li, pre, blockquote');
            var targetLine = {current_line};
            var currentLineNum = 0;
            
            for (var i = 0; i < lines.length; i++) {{
                var text = lines[i].textContent || '';
                if (text.trim()) {{
                    currentLineNum++;
                    if (currentLineNum === targetLine) {{
                        // 滚动到该元素并高亮
                        lines[i].scrollIntoView({{behavior: 'smooth', block: 'center'}});
                        lines[i].style.transition = 'background-color 0.3s';
                        lines[i].style.backgroundColor = 'rgba(255, 235, 59, 0.4)';
                        
                        // 2秒后取消高亮
                        setTimeout(function() {{
                            lines[i].style.backgroundColor = 'transparent';
                        }}, 2000);
                        return true;
                    }}
                }}
            }}
            return false;
        }})();
        """
        self.preview.page().runJavaScript(script)

    def on_editor_cursor_changed(self):
        """编辑器光标位置改变事件 - 用于行级同步"""
        if self._is_syncing:
            return
            
        cursor = self.editor.editor.textCursor()
        current_line = cursor.blockNumber() + 1
        
        # 如果行号变化超过一定阈值，才同步
        if abs(current_line - self._last_sync_line) >= 1:
            self._last_sync_line = current_line
            self.sync_preview_to_editor_line(current_line)

    def sync_preview_to_editor_line(self, line_number):
        """将预览界面滚动到与编辑器行对应的位置"""
        content = self.editor.toPlainText()
        lines = content.split('\n')
        
        if line_number > len(lines):
            line_number = len(lines)
        
        # 计算当前行之前的文本长度比例
        before_text = '\n'.join(lines[:line_number])
        
        script = f"""
        (function() {{
            var doc = document.documentElement;
            var win = window;
            var totalHeight = doc.scrollHeight - win.innerHeight;
            
            // 估算当前位置
            var text = `{before_text[:500]}`;
            var ratio = text.length / {len(before_text)};
            ratio = Math.min(Math.max(ratio, 0), 1);
            
            var targetScroll = totalHeight * ratio;
            window.scrollTo({{top: targetScroll, behavior: 'smooth'}});
        }})();
        """
        self.preview.page().runJavaScript(script)

    def on_cursor_changed(self):
        """光标位置改变事件（保留用于兼容性）"""
        pass

    def scroll_to_top(self):
        """滚动到顶部"""
        self.preview.page().runJavaScript("window.scrollTo(0, 0);")

    def scroll_to_bottom(self):
        """滚动到底部"""
        self.preview.page().runJavaScript(
            "window.scrollTo(0, document.body.scrollHeight);"
        )

    def sync_preview_scroll(self, value):
        """同步预览界面的滚动位置"""
        # 获取编辑界面的滚动条
        editor_scroll_bar = self.editor.editor.verticalScrollBar()
        editor_max = editor_scroll_bar.maximum()
        
        if editor_max > 0:
            # 计算编辑界面滚动位置的百分比
            percentage = (value / editor_max) * 100

            # 滚动预览窗口到相同的百分比位置
            script = f"""
            (function() {{
                var win = window;
                var doc = document.documentElement;
                var scrollHeight = doc.scrollHeight - win.innerHeight;
                var targetScroll = (scrollHeight * {percentage}) / 100;
                window.scrollTo({{top: targetScroll, behavior: 'smooth'}});
            }})();
            """
            self.preview.page().runJavaScript(script)

    def setup_preview_scroll_listener(self, success):
        """设置预览界面的滚动事件监听器"""
        if success:
            # 注入JavaScript代码来监听滚动事件
            script = """
            (function() {
                var win = window;
                var doc = document.documentElement;
                var lastScrollTop = 0;
                
                // 等待WebChannel初始化
                new QWebChannel(qt.webChannelTransport, function(channel) {
                    var pywebchannel = channel.objects.pywebchannel;
                    
                    win.addEventListener('scroll', function() {
                        var scrollTop = win.pageYOffset || doc.scrollTop;
                        var scrollHeight = doc.scrollHeight - win.innerHeight;
                        var percentage = scrollHeight > 0 ? (scrollTop / scrollHeight) * 100 : 0;
                        
                        // 避免频繁触发
                        if (Math.abs(percentage - lastScrollTop) > 1) {
                            lastScrollTop = percentage;
                            // 发送滚动位置到Python
                            pywebchannel.syncEditorScroll(percentage);
                        }
                    });
                });
            })();
            """
            self.preview.page().runJavaScript(script)

    def sync_editor_scroll(self, percentage):
        """同步编辑界面的滚动位置"""
        # 获取编辑界面的滚动条
        editor_scroll_bar = self.editor.editor.verticalScrollBar()
        editor_max = editor_scroll_bar.maximum()
        
        if editor_max > 0:
            # 计算编辑界面应该滚动到的位置
            value = (percentage / 100) * editor_max
            editor_scroll_bar.setValue(int(value))

    def on_mouse_moved(self, event):
        """鼠标移动时同步预览滚动位置"""
        # 不再处理鼠标移动事件，只在光标位置改变时同步
        pass

    def render_preview(self):
        """渲染预览"""
        content = self.editor.toPlainText()

        # 保存当前滚动位置
        def save_scroll_pos(pos):
            self._last_preview_scroll = pos

        def do_render():
            if not content:
                html = renderer.render("", theme_manager.current_theme, self.current_file)
                self.preview.setHtml(html)
                return

            # 获取当前光标所在的行号
            line, column = self.editor.get_cursor_position()
            
            # 渲染Markdown内容
            html = renderer.render(content, theme_manager.current_theme, self.current_file)
            
            # 添加代码复制按钮和行高亮脚本
            enhance_script = f"""
            <script>
            document.addEventListener('DOMContentLoaded', function() {{
                // 为所有代码块添加复制按钮
                var codeBlocks = document.querySelectorAll('pre code, pre');
                codeBlocks.forEach(function(codeBlock) {{
                    var pre = codeBlock.tagName === 'PRE' ? codeBlock : codeBlock.parentElement;
                    if (pre && !pre.querySelector('.copy-btn')) {{
                        var copyBtn = document.createElement('button');
                        copyBtn.className = 'copy-btn';
                        copyBtn.textContent = '复制';
                        copyBtn.style.cssText = 'position: absolute; top: 4px; right: 4px; padding: 4px 8px; font-size: 12px; background: rgba(0,0,0,0.5); color: white; border: none; border-radius: 3px; cursor: pointer; opacity: 0; transition: opacity 0.2s;';
                        pre.style.cssText = 'position: relative; ' + (pre.style.cssText || '');
                        pre.addEventListener('mouseenter', function() {{ copyBtn.style.opacity = '1'; }});
                        pre.addEventListener('mouseleave', function() {{ copyBtn.style.opacity = '0'; }});
                        copyBtn.addEventListener('click', function(e) {{
                            e.preventDefault();
                            e.stopPropagation();
                            var text = codeBlock.textContent || codeBlock.innerText;
                            navigator.clipboard.writeText(text).then(function() {{
                                copyBtn.textContent = '已复制!';
                                setTimeout(function() {{ copyBtn.textContent = '复制'; }}, 1500);
                            }});
                        }});
                        pre.appendChild(copyBtn);
                    }}
                }});
                
                // 滚动到当前编辑行附近
                var lines = document.querySelectorAll('p, h1, h2, h3, h4, h5, h6, ul, ol, pre');
                if (lines.length > 0) {{
                    var targetLine = Math.min({line} - 1, lines.length - 1);
                    if (targetLine >= 0) {{
                        lines[targetLine].scrollIntoView({{behavior: 'smooth', block: 'center'}});
                        lines[targetLine].style.backgroundColor = 'rgba(255, 235, 59, 0.3)';
                        setTimeout(function() {{
                            lines[targetLine].style.backgroundColor = '';
                        }}, 3000);
                    }}
                }}
            }});
            </script>
            """
            
            # 将脚本添加到HTML中
            html = html.replace('</body>', enhance_script + '</body>')
            
            # 设置预览内容
            self.preview.setHtml(html)

        # 先获取当前滚动位置
        self.preview.page().runJavaScript("window.pageYOffset", save_scroll_pos)
        
        # 然后执行渲染
        do_render()

    def load_file(self, file_path):
        """加载文件"""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            self.editor.setPlainText(content)
            self.current_file = file_path
            self.current_url = None
            self.is_modified = False

            self.render_preview()

            self.titleChanged.emit(os.path.basename(file_path))

        except Exception as e:
            print(f"加载文件失败: {e}")
    
    def load_url(self, url):
        """加载URL"""
        try:
            # 设置加载标志
            self._is_loading = True
            
            # 连接加载状态信号
            self.preview.loadStarted.connect(self.on_load_started)
            # 只在加载完成时重置标志
            self.preview.loadFinished.connect(self.on_load_finished)
            self.preview.urlChanged.connect(self.on_url_changed)
            
            # 使用QUrl对象
            self.preview.load(QUrl(url))
            self.current_url = url
            self.current_file = None
            self.is_modified = False
            
            # 隐藏编辑器，只显示预览
            self.editor.hide()
            self.splitter.setStretchFactor(0, 0)
            self.splitter.setStretchFactor(1, 1)
            
            # 显示标题
            if url.startswith('file:///'):
                # 对于本地文件，使用文件名称作为标题
                import urllib.parse
                import os
                file_path = urllib.parse.unquote(url[8:])  # 移除 file:/// 前缀
                file_name = os.path.basename(file_path)
                self.titleChanged.emit(file_name)
            else:
                # 对于网络URL，显示地址作为标题
                self.titleChanged.emit(url)
            
            # 添加网页历史记录
            from config_manager import config_manager
            config_manager.add_web_history(url)
        except Exception as e:
            print(f"加载URL失败: {e}")
            # 发生错误时重置标志
            self._is_loading = False
    
    def on_load_started(self):
        """网页开始加载"""
        # 不直接访问parent_window的status_label，避免引用错误
        pass
    
    def on_load_finished(self, success):
        """网页加载完成"""
        # 重置加载标志
        self._is_loading = False
        # 不直接访问parent_window的status_label，避免引用错误
        pass
    
    def on_url_changed(self, url):
        """URL改变"""
        new_url = url.toString()
        self.current_url = new_url
        
        # 显示标题
        if new_url.startswith('file:///'):
            # 对于本地文件，使用文件名称作为标题
            import urllib.parse
            import os
            file_path = urllib.parse.unquote(new_url[8:])  # 移除 file:/// 前缀
            file_name = os.path.basename(file_path)
            self.titleChanged.emit(file_name)
        else:
            # 对于网络URL，显示地址作为标题
            self.titleChanged.emit(new_url)
        
        # 添加网页历史记录
        try:
            from config_manager import config_manager
            config_manager.add_web_history(new_url)
        except Exception as e:
            print(f"添加网页历史记录失败: {e}")

    def save_file(self, file_path=None):
        """保存文件"""
        if file_path is None:
            file_path = self.current_file

        if not file_path:
            return False

        try:
            # 如果是网页格式，保存内容为其网址信息
            if self.current_url:
                content = f"# 网页链接\n\n{self.current_url}"
            else:
                content = self.editor.toPlainText()
                
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)

            self.current_file = file_path
            self.is_modified = False

            self.titleChanged.emit(os.path.basename(file_path))

            return True

        except Exception as e:
            print(f"保存文件失败: {e}")
            return False

    def auto_save(self):
        """自动保存"""
        if self.is_modified and self.current_file:
            self.save_file()

    def apply_theme(self, theme_name):
        """应用主题"""
        theme = theme_manager.get_theme(theme_name)

        self.editor.set_theme(theme)
        
        # 更新编辑工具栏主题
        if hasattr(self, 'edit_toolbar'):
            self.edit_toolbar.set_theme(theme_name)

        bg_color = theme.get("preview_bg", "#ffffff")
        self.preview.setStyleSheet(f"background-color: {bg_color};")

        self.render_preview()

    def set_zoom_level(self, level):
        """设置缩放级别"""
        self.zoom_level = level
        zoom_factor = level / 100.0
        self.preview.setZoomFactor(zoom_factor)

    def get_cursor_position(self):
        """获取光标位置"""
        return self.editor.get_cursor_position()

    def get_content(self):
        """获取内容"""
        return self.editor.toPlainText()

    def set_content(self, content):
        """设置内容"""
        self.editor.setPlainText(content)

    def get_file_path(self):
        """获取文件路径"""
        return self.current_file

    def get_file_name(self):
        """获取文件名"""
        if self.current_file:
            return os.path.basename(self.current_file)
        return "未命名"

    def is_modified_file(self):
        """是否已修改"""
        return self.is_modified

    def get_stats(self):
        """获取统计信息"""
        return {
            "lines": self.editor.get_line_count(),
            "chars": self.editor.get_char_count(),
            "words": self.editor.get_word_count(),
        }

    def show_web_context_menu(self, position):
        """显示网页右键菜单"""
        menu = QMenu(self)
        
        # 常用web指令
        reload_action = QAction("刷新", self)
        reload_action.triggered.connect(self.preview.reload)
        menu.addAction(reload_action)
        
        back_action = QAction("后退", self)
        back_action.triggered.connect(self.preview.back)
        back_action.setEnabled(self.preview.history().canGoBack())
        menu.addAction(back_action)
        
        forward_action = QAction("前进", self)
        forward_action.triggered.connect(self.preview.forward)
        forward_action.setEnabled(self.preview.history().canGoForward())
        menu.addAction(forward_action)
        
        menu.addSeparator()
        
        zoom_in_action = QAction("放大", self)
        zoom_in_action.triggered.connect(lambda: self.set_zoom_level(self.zoom_level + 10))
        menu.addAction(zoom_in_action)
        
        zoom_out_action = QAction("缩小", self)
        zoom_out_action.triggered.connect(lambda: self.set_zoom_level(self.zoom_level - 10))
        menu.addAction(zoom_out_action)
        
        reset_zoom_action = QAction("重置缩放", self)
        reset_zoom_action.triggered.connect(lambda: self.set_zoom_level(100))
        menu.addAction(reset_zoom_action)
        
        menu.addSeparator()
        
        copy_action = QAction("复制", self)
        copy_action.triggered.connect(lambda: self.preview.page().triggerAction(QWebEngineView.WebAction.Copy))
        menu.addAction(copy_action)
        
        select_all_action = QAction("全选", self)
        select_all_action.triggered.connect(lambda: self.preview.page().triggerAction(QWebEngineView.WebAction.SelectAll))
        menu.addAction(select_all_action)
        
        menu.addSeparator()
        
        view_source_action = QAction("查看源代码", self)
        view_source_action.triggered.connect(self.view_page_source)
        menu.addAction(view_source_action)
        
        menu.exec(self.preview.mapToGlobal(position))
    
    def view_page_source(self):
        """查看页面源代码"""
        self.preview.page().runJavaScript("document.documentElement.outerHTML", self.show_source)
    
    def on_refresh_clicked(self):
        """刷新按钮点击事件"""
        if self.current_url:
            # 如果是网页标签页，使用默认的 reload 行为
            self.preview.reload()
        else:
            # 如果是本地文档，重新从编辑器获取最新的文本内容并渲染
            self.render_preview()
    
    def show_source(self, source):
        """显示页面源代码"""
        from PyQt6.QtWidgets import QDialog, QTextEdit, QVBoxLayout, QPushButton
        
        dialog = QDialog(self)
        dialog.setWindowTitle("页面源代码")
        dialog.resize(800, 600)
        
        layout = QVBoxLayout(dialog)
        
        text_edit = QTextEdit()
        text_edit.setPlainText(source)
        text_edit.setReadOnly(True)
        layout.addWidget(text_edit)
        
        close_button = QPushButton("关闭")
        close_button.clicked.connect(dialog.close)
        layout.addWidget(close_button)
        
        dialog.exec()
    
    def go_home(self):
        """回到首页"""
        if self.current_url:
            # 对于网页标签页，重新加载初始URL
            self.preview.load(QUrl(self.current_url))
        else:
            # 对于本地文档，重新渲染预览
            self.render_preview()

    def update_nav_buttons(self):
        """更新导航按钮状态"""
        history = self.preview.history()
        self.btn_back.setEnabled(history.canGoBack())
        self.btn_forward.setEnabled(history.canGoForward())
    
    def handle_navigation_request(self, request):
        """处理导航请求"""
        # 如果正在加载，不处理导航请求，避免递归
        if self._is_loading:
            request.accept()
            return
            
        # 暂时简化处理，只对http和https链接在新标签页中打开
        # 对于其他类型的导航请求，允许默认行为
        url = request.url().toString()
        
        # 检查是否是http或https链接
        if url.startswith('http://') or url.startswith('https://'):
            # 使用预先设置的parent_window
            if self.parent_window and hasattr(self.parent_window, 'new_web_tab'):
                # 只在主窗口中打开新标签页，避免递归调用
                self.parent_window.new_web_tab(url)
                # 阻止默认导航
                request.reject()
            else:
                # 找不到主窗口，允许默认行为
                request.accept()
        else:
            # 其他类型的导航（如页面内部导航、data URL等），允许默认行为
            request.accept()

    def close_tab(self):
        """关闭标签页"""
        if self.auto_save_timer.isActive():
            self.auto_save_timer.stop()
        
        if hasattr(self, 'history_check_timer') and self.history_check_timer.isActive():
            self.history_check_timer.stop()

        return True
    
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
                        # 通知主窗口打开文件
                        from config_manager import config_manager
                        config_manager.set_last_directory(os.path.dirname(file_path))
                        config_manager.add_recent_file(file_path)
                        
                        # 查找主窗口
                        parent = self.parent_window
                        while parent and not hasattr(parent, 'new_tab'):
                            parent = parent.parent()
                        
                        if parent and hasattr(parent, 'new_tab'):
                            parent.new_tab(file_path)


class MarkdownTabWidget(QTabWidget):
    """Markdown标签页容器"""

    tabCloseRequested = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        # 创建自定义TabBar
        self.custom_tab_bar = CustomTabBar()
        self.setTabBar(self.custom_tab_bar)
        # 设置标签页属性
        self.setTabsClosable(True)
        self.setMovable(True)
        # 连接自定义TabBar的tabCloseRequested信号
        self.custom_tab_bar.tabCloseRequested.connect(self.close_tab)
        # 连接QTabWidget的tabCloseRequested信号（防止默认行为）
        self.tabCloseRequested.connect(self.close_tab)
        # 启用拖放功能
        self.setAcceptDrops(True)
        # 启用自定义右键菜单
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_tab_context_menu)
        # 启用标签栏滚动
        self.setTabBarAutoHide(False)
    

    

            

    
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
                        # 通知主窗口打开文件
                        from config_manager import config_manager
                        config_manager.set_last_directory(os.path.dirname(file_path))
                        config_manager.add_recent_file(file_path)
                        
                        # 查找主窗口
                        parent = self.parent()
                        while parent and not hasattr(parent, 'new_tab'):
                            parent = parent.parent()
                        
                        if parent and hasattr(parent, 'new_tab'):
                            parent.new_tab(file_path)

    def add_tab(self, file_path=None):
        """添加标签页"""
        tab = MarkdownTab(self, file_path)
        tab.contentChanged.connect(lambda: self.on_tab_content_changed(tab))

        if file_path:
            title = os.path.basename(file_path)
        else:
            title = "未命名"

        index = super().addTab(tab, title)

        tab.titleChanged.connect(lambda t: self.update_tab_title(self.indexOf(tab), t))

        return index, tab
    
    def add_web_tab(self, url):
        """添加网页标签页"""
        tab = MarkdownTab(self, url=url)
        tab.contentChanged.connect(lambda: self.on_tab_content_changed(tab))

        # 优化标题显示，避免地址过长
        title = self._shorten_url(url)
        index = super().addTab(tab, title)

        tab.titleChanged.connect(lambda t: self.update_tab_title(self.indexOf(tab), self._shorten_url(t)))

        return index, tab
    
    def _shorten_url(self, url):
        """缩短URL，使其适合作为标签页标题"""
        if len(url) > 30:
            # 保留协议和域名，缩短路径
            if '://' in url:
                protocol, rest = url.split('://', 1)
                if '/' in rest:
                    domain, path = rest.split('/', 1)
                    if len(domain) > 20:
                        domain = domain[:20] + '...'
                    return f"{protocol}://{domain}"
                return f"{protocol}://{rest[:25]}..."
            return url[:25] + '...'
        return url

    def on_tab_content_changed(self, tab):
        """标签页内容改变"""
        index = self.indexOf(tab)
        if index >= 0:
            title = tab.get_file_name()
            if tab.is_modified_file():
                title = "• " + title
            self.setTabText(index, title)

    def update_tab_title(self, index, title):
        """更新标签页标题"""
        if index >= 0:
            tab = self.widget(index)
            if tab and tab.is_modified_file():
                title = "• " + title
            self.setTabText(index, title)

    def close_tab(self, index):
        """关闭标签页"""
        if index >= 0:
            tab = self.widget(index)
            if tab:
                tab.close_tab()
            self.removeTab(index)

    def get_current_tab(self):
        """获取当前标签页"""
        index = self.currentIndex()
        if index >= 0:
            return self.widget(index)
        return None
    
    def show_tab_context_menu(self, position):
        """显示标签页右键菜单"""
        from PyQt6.QtWidgets import QMenu
        menu = QMenu(self)
        
        # 新建标签页
        new_tab_action = menu.addAction("新建")
        new_tab_action.triggered.connect(self.add_new_tab)
        
        # 打开文件
        open_file_action = menu.addAction("打开")
        open_file_action.triggered.connect(self.open_file_dialog)
        
        # 打开网页
        open_web_action = menu.addAction("打开网页")
        open_web_action.triggered.connect(self.open_web_dialog)
        
        menu.addSeparator()
        
        # 关闭当前标签页
        close_current_action = menu.addAction("关闭当前标签")
        close_current_action.triggered.connect(self.close_current_tab)
        
        # 关闭其他标签页
        close_others_action = menu.addAction("关闭其他标签")
        close_others_action.triggered.connect(self.close_other_tabs)
        
        # 关闭全部标签页
        close_all_action = menu.addAction("关闭全部标签")
        close_all_action.triggered.connect(self.close_all_tabs)
        
        menu.addSeparator()
        
        # 保存当前标签页
        save_current_action = menu.addAction("保存当前标签")
        save_current_action.triggered.connect(self.save_current_tab)
        
        # 保存并关闭当前标签页
        save_close_action = menu.addAction("保存并关闭")
        save_close_action.triggered.connect(self.save_and_close_current_tab)
        
        menu.addSeparator()
        
        # 刷新当前标签页
        refresh_action = menu.addAction("刷新")
        refresh_action.triggered.connect(self.refresh_current_tab)
        
        menu.exec(self.mapToGlobal(position))
    
    def add_new_tab(self):
        """添加新标签页"""
        # 查找主窗口并调用其 new_tab 方法
        parent = self.parent()
        while parent and not hasattr(parent, 'new_tab'):
            parent = parent.parent()
        
        if parent and hasattr(parent, 'new_tab'):
            parent.new_tab()
    
    def open_file_dialog(self):
        """打开文件对话框"""
        # 查找主窗口并调用其 open_file 方法
        parent = self.parent()
        while parent and not hasattr(parent, 'open_file'):
            parent = parent.parent()
        
        if parent and hasattr(parent, 'open_file'):
            parent.open_file()
    
    def open_web_dialog(self):
        """打开网页对话框"""
        # 查找主窗口并调用其 open_web_page 方法
        parent = self.parent()
        while parent and not hasattr(parent, 'open_web_page'):
            parent = parent.parent()
        
        if parent and hasattr(parent, 'open_web_page'):
            parent.open_web_page()
    
    def close_current_tab(self):
        """关闭当前标签页"""
        current_index = self.currentIndex()
        if current_index >= 0:
            self.close_tab(current_index)
    
    def close_other_tabs(self):
        """关闭其他标签页"""
        current_index = self.currentIndex()
        if current_index >= 0:
            # 从后往前关闭，避免索引变化
            for i in range(self.count() - 1, -1, -1):
                if i != current_index:
                    self.close_tab(i)
    
    def close_all_tabs(self):
        """关闭全部标签页"""
        for i in range(self.count() - 1, -1, -1):
            self.close_tab(i)
    
    def save_current_tab(self):
        """保存当前标签页"""
        current_tab = self.get_current_tab()
        if current_tab:
            current_tab.save_file()
    
    def save_and_close_current_tab(self):
        """保存并关闭当前标签页"""
        current_tab = self.get_current_tab()
        if current_tab:
            current_tab.save_file()
            current_index = self.currentIndex()
            if current_index >= 0:
                self.close_tab(current_index)
    
    def refresh_current_tab(self):
        """刷新当前标签页"""
        current_tab = self.get_current_tab()
        if current_tab:
            if current_tab.current_url:
                # 如果是网页标签页，刷新网页
                current_tab.preview.reload()
            else:
                # 如果是本地文件，重新渲染预览
                current_tab.render_preview()
