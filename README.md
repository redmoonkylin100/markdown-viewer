# Markdown Viewer

一个功能强大、界面美观的Markdown文件查看器，支持实时预览、主题切换、文档大纲等功能。

## 功能特性

- 📝 **实时预览**：编辑Markdown文件时实时显示渲染效果
- 🎨 **主题切换**：内置多种主题，支持自定义主题
- 📋 **文档大纲**：自动生成文档大纲，方便导航
- 🔍 **查找替换**：支持文本查找和替换功能
- 🔄 **缩放功能**：支持调整预览和编辑器的缩放级别
- 📁 **文件管理**：支持打开、保存、新建Markdown文件
- 🌐 **网页浏览**：支持打开网页链接
- 💾 **历史记录**：记录最近打开的文件

## 系统要求

- Windows 10/11
- Python 3.8+
- PyQt6
- Markdown
- Pygments
- BeautifulSoup4

## 安装方法

### 方法一：直接运行可执行文件

1. 从[GitHub Releases](https://github.com/markdown-viewer/markdown-viewer/releases)下载最新的可执行文件
2. 解压后运行 `MarkdownViewer.exe`

### 方法二：从源码安装

1. 克隆代码库：
   ```bash
   git clone https://github.com/markdown-viewer/markdown-viewer.git
   cd markdown-viewer
   ```

2. 安装依赖：
   ```bash
   pip install -r requirements.txt
   ```

3. 运行程序：
   ```bash
   python markdown_viewer.py
   ```

## 使用说明

1. **打开文件**：点击工具栏的"打开"按钮或使用快捷键 `Ctrl+O`
2. **新建文件**：点击工具栏的"新建"按钮或使用快捷键 `Ctrl+N`
3. **保存文件**：点击工具栏的"保存"按钮或使用快捷键 `Ctrl+S`
4. **切换主题**：在工具栏的主题下拉菜单中选择喜欢的主题
5. **显示/隐藏大纲**：点击工具栏的"大纲"按钮
6. **显示/隐藏编辑器**：点击工具栏的"编辑"按钮
7. **缩放调整**：使用工具栏的缩放滑块或快捷键 `Ctrl++`/`Ctrl+-`

## 快捷键

- `Ctrl+N`：新建文件
- `Ctrl+O`：打开文件
- `Ctrl+S`：保存文件
- `Ctrl+Shift+S`：另存为
- `Ctrl+F`：查找和替换
- `Ctrl++`：放大
- `Ctrl+-`：缩小
- `Ctrl+0`：重置缩放

## 项目结构

```
markdown-viewer/
├── markdown_viewer/          # 主源码目录
│   ├── __init__.py
│   ├── main_window.py        # 主窗口类
│   ├── markdown_viewer.py    # 主程序入口
│   ├── markdown_tab.py       # 标签页类
│   ├── markdown_renderer.py  # Markdown渲染器
│   ├── enhanced_editor.py    # 增强编辑器
│   ├── edit.py               # 编辑功能
│   ├── theme_manager.py      # 主题管理器
│   ├── config_manager.py     # 配置管理器
│   └── utils.py              # 工具函数
├── docs/                     # 文档目录
├── tests/                    # 测试目录
├── config.json               # 配置文件
├── history.json              # 历史记录
├── README.md                 # 项目说明
├── LICENSE                   # 许可证
├── requirements.txt          # 依赖列表
└── setup.py                  # 安装配置
```

## 贡献

欢迎贡献代码、报告问题或提出建议！请在GitHub上提交Issue或Pull Request。

## 许可证

本项目采用MIT许可证，详见[LICENSE](LICENSE)文件。

## 联系方式

- GitHub: [https://github.com/redmoonkylin100](https://github.com/redmoonkylin100)
- Email: redmoonk@qq.com
