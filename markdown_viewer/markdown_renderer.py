#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Markdown渲染器模块
"""

import markdown
import re
import os
import threading
from datetime import datetime
from bs4 import BeautifulSoup
from pygments import highlight
from pygments.lexers import get_lexer_by_name, TextLexer
from pygments.formatters import HtmlFormatter
from theme_manager import theme_manager


class MarkdownRenderer:
    """Markdown渲染器"""

    def __init__(self):
        self.md = None
        self.cache = {}
        self.cache_max_size = 10
        self.render_timeout = 30
        self._init_markdown()

    def _init_markdown(self):
        """初始化Markdown解析器"""
        extensions = [
            "extra",
            "codehilite",
            "nl2br",
            "sane_lists",
            "toc",
            "tables",
            "fenced_code",
        ]

        extension_configs = {
            "codehilite": {
                "css_class": "highlight",
                "linenums": False,
            },
            "toc": {
                "permalink": True,
            },
        }

        self.md = markdown.Markdown(
            extensions=extensions, extension_configs=extension_configs
        )

    def render(self, content, theme_name="light", file_path=None):
        """渲染Markdown内容"""
        if not content:
            return self._get_empty_html(theme_name)

        cache_key = self._get_cache_key(content, theme_name)
        if cache_key in self.cache:
            return self.cache[cache_key]

        try:
            html = self._render_content(content, theme_name, file_path)

            if len(self.cache) >= self.cache_max_size:
                oldest_key = next(iter(self.cache))
                del self.cache[oldest_key]

            self.cache[cache_key] = html
            return html

        except Exception as e:
            print(f"渲染失败: {e}")
            return self._get_error_html(str(e), theme_name)

    def _render_content(self, content, theme_name, file_path):
        """渲染Markdown内容（内部方法）"""
        self.md.reset()

        html_body = self.md.convert(content)

        html_body = self._process_relative_paths(html_body, file_path)

        html_body = self._add_image_viewer_script(html_body)

        html_body = self._process_anchor_links(html_body, content)

        full_html = self._wrap_html(html_body, theme_name)

        return full_html

    def _get_cache_key(self, content, theme_name):
        """获取缓存键"""
        import hashlib

        content_hash = hashlib.md5(content.encode("utf-8")).hexdigest()
        return f"{theme_name}:{content_hash}"

    def _wrap_html(self, body_html, theme_name):
        """包装为完整HTML"""
        stylesheet = theme_manager.get_webview_stylesheet(theme_name)

        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <script type="text/javascript" src="qrc:///qtwebchannel/qwebchannel.js"></script>
    <style>
{stylesheet}
    </style>
</head>
<body>
{body_html}
</body>
</html>"""
        return html

    def _get_empty_html(self, theme_name):
        """获取空内容HTML"""
        return self._wrap_html('<p style="color: #999;">无内容</p>', theme_name)

    def _get_error_html(self, error_msg, theme_name):
        """获取错误HTML"""
        error_html = f'<div style="color: #e74c3c; padding: 20px;"><h3>渲染错误</h3><p>{error_msg}</p></div>'
        return self._wrap_html(error_html, theme_name)

    def _process_relative_paths(self, html, file_path):
        """处理相对路径"""
        if not file_path:
            return html

        base_dir = os.path.dirname(os.path.abspath(file_path))

        soup = BeautifulSoup(html, "html.parser")

        for img in soup.find_all("img"):
            src = img.get("src", "")
            if src and not src.startswith(("http://", "https://", "data:", "#")):
                if not os.path.isabs(src):
                    new_src = os.path.normpath(os.path.join(base_dir, src))
                    if os.path.exists(new_src):
                        new_src = "file:///" + new_src.replace("\\", "/")
                        img["src"] = new_src

        for a in soup.find_all("a", href=True):
            href = a["href"]
            if href and not href.startswith(("http://", "https://", "mailto:", "#")):
                if not os.path.isabs(href):
                    new_href = os.path.normpath(os.path.join(base_dir, href))
                    if os.path.exists(new_href):
                        new_href = "file:///" + new_href.replace("\\", "/")
                        a["href"] = new_href

        return str(soup)

    def _add_image_viewer_script(self, html):
        """添加图片查看器脚本"""
        script = """
        <script>
        document.addEventListener('DOMContentLoaded', function() {
            // 添加复制按钮到代码块
            var codeBlocks = document.querySelectorAll('pre');
            codeBlocks.forEach(function(pre) {
                if (pre.querySelector('.copy-btn')) return;
                
                var btn = document.createElement('button');
                btn.className = 'copy-btn';
                btn.textContent = '复制';
                btn.onclick = function(e) {
                    e.stopPropagation();
                    var code = pre.querySelector('code');
                    var textToCopy = code ? code.textContent : pre.textContent;
                    
                    if (navigator.clipboard && navigator.clipboard.writeText) {
                        navigator.clipboard.writeText(textToCopy).then(function() {
                            btn.textContent = '已复制!';
                            setTimeout(function() { btn.textContent = '复制'; }, 2000);
                        }).catch(function() {
                            fallbackCopy(textToCopy, btn);
                        });
                    } else {
                        fallbackCopy(textToCopy, btn);
                    }
                };
                
                function fallbackCopy(text, btn) {
                    var textarea = document.createElement('textarea');
                    textarea.value = text;
                    textarea.style.position = 'fixed';
                    textarea.style.opacity = '0';
                    document.body.appendChild(textarea);
                    textarea.select();
                    try {
                        document.execCommand('copy');
                        btn.textContent = '已复制!';
                        setTimeout(function() { btn.textContent = '复制'; }, 2000);
                    } catch (err) {
                        btn.textContent = '复制失败';
                    }
                    document.body.removeChild(textarea);
                }
                
                pre.style.position = 'relative';
                pre.appendChild(btn);
            });
            
            // 图片点击放大
            var images = document.querySelectorAll('img');
            images.forEach(function(img) {
                img.addEventListener('click', function() {
                    if (window.imageViewer) {
                        window.imageViewer.show(this.src);
                    }
                });
            });
            
            // 鼠标滚轮缩放
            document.body.addEventListener('wheel', function(e) {
                if (e.ctrlKey) {
                    e.preventDefault();
                    var currentZoom = parseFloat(document.body.style.fontSize) || 14;
                    var delta = e.deltaY > 0 ? -1 : 1;
                    var newZoom = Math.max(8, Math.min(32, currentZoom + delta));
                    document.body.style.fontSize = newZoom + 'px';
                }
            }, { passive: false });
        });
        </script>
        """
        return html + script

    def _process_anchor_links(self, html, content):
        """处理锚点链接"""
        headings = self._extract_headings(content)

        anchor_map = {}
        for heading in headings:
            text = heading["text"]
            anchor = self._generate_anchor(text)
            anchor_map[anchor] = heading

        soup = BeautifulSoup(html, "html.parser")

        for a in soup.find_all("a", href=True):
            href = a["href"]
            if href.startswith("#"):
                anchor = href[1:]
                if anchor in anchor_map:
                    a["onclick"] = f"window.scrollToHeading('{anchor}'); return false;"

        script = (
            """
        <script>
        window.headings = """
            + str(anchor_map)
            + """;
        
        window.scrollToHeading = function(anchor) {
            var elements = document.querySelectorAll('[id="' + anchor + '"], [name="' + anchor + '"]');
            if (elements.length > 0) {
                elements[0].scrollIntoView({behavior: 'smooth'});
            }
        };
        </script>
        """
        )

        return str(soup) + script

    def _extract_headings(self, content):
        """提取标题"""
        headings = []
        lines = content.split("\n")
        for line in lines:
            match = re.match(r"^(#{1,6})\s+(.+)$", line.strip())
            if match:
                level = len(match.group(1))
                text = match.group(2).strip()
                headings.append({"level": level, "text": text})
        return headings

    def _generate_anchor(self, text):
        """生成锚点"""
        anchor = text.lower()
        anchor = re.sub(r"[^\w\u4e00-\u9fff-]", "", anchor)
        anchor = anchor.replace(" ", "-")
        return anchor

    def clear_cache(self):
        """清空缓存"""
        self.cache.clear()

    def update_theme(self, theme_name):
        """更新主题（需要重新渲染）"""
        self.clear_cache()


class AsyncMarkdownRenderer:
    """异步Markdown渲染器"""

    def __init__(self, renderer=None):
        self.renderer = renderer or MarkdownRenderer()
        self.rendering = False
        self.abort_flag = False

    def render(self, content, theme_name="light", file_path=None, callback=None):
        """异步渲染"""
        if self.rendering:
            return

        self.rendering = True
        self.abort_flag = False

        def render_in_thread():
            try:
                result = self.renderer.render(content, theme_name, file_path)

                if callback and not self.abort_flag:
                    callback(result)
            except Exception as e:
                print(f"异步渲染失败: {e}")
            finally:
                self.rendering = False

        thread = threading.Thread(target=render_in_thread, daemon=True)
        thread.start()

    def abort(self):
        """中止渲染"""
        self.abort_flag = True


renderer = MarkdownRenderer()
