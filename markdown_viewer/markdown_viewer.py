#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Markdown Viewer 主程序入口
"""

import sys
import os
import subprocess

# 添加Qt6 bin路径到PATH环境变量，解决DLL加载失败问题
try:
    # 尝试找到PyQt6的安装路径
    import PyQt6
    pyqt6_path = os.path.dirname(PyQt6.__file__)
    qt6_bin_path = os.path.join(pyqt6_path, 'Qt6', 'bin')
    if os.path.exists(qt6_bin_path):
        os.environ['PATH'] = qt6_bin_path + ';' + os.environ.get('PATH', '')
except Exception:
    pass

APP_NAME = "MarkdownViewer"
APP_VERSION = "2.0.0"

WINREG_AVAILABLE = False

if sys.platform == "win32":
    try:
        import winreg

        WINREG_AVAILABLE = True
    except ImportError:
        WINREG_AVAILABLE = False


def setup_virtual_env():
    """设置虚拟环境"""
    venv_dir = os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), "venv")
    
    if not os.path.exists(venv_dir):
        print("创建虚拟环境...")
        try:
            subprocess.check_call([sys.executable, "-m", "venv", venv_dir])
            print("虚拟环境创建成功")
        except Exception as e:
            print(f"创建虚拟环境失败: {e}")
            return False
    
    # 激活虚拟环境
    if sys.platform == "win32":
        python_exe = os.path.join(venv_dir, "Scripts", "python.exe")
    else:
        python_exe = os.path.join(venv_dir, "bin", "python")
    
    return python_exe


def install_dependencies(python_exe=None):
    """安装依赖库"""
    deps = ["markdown", "pygments", "PyQt6", "PyQt6-WebEngine", "beautifulsoup4"]
    
    print("安装依赖库...")
    try:
        if python_exe:
            subprocess.check_call([python_exe, "-m", "pip", "install", "--upgrade", "pip"])
            subprocess.check_call([python_exe, "-m", "pip", "install"] + deps)
        else:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])
            subprocess.check_call([sys.executable, "-m", "pip", "install"] + deps)
        print("依赖库安装成功")
        return True
    except Exception as e:
        print(f"安装依赖库失败: {e}")
        return False


def check_dependencies():
    """检查依赖库是否安装"""
    missing_deps = []

    try:
        import markdown
    except ImportError:
        missing_deps.append("markdown")

    try:
        import pygments
    except ImportError:
        missing_deps.append("pygments")

    try:
        from PyQt6 import QtWebEngineWidgets
    except ImportError:
        missing_deps.append("PyQtWebEngine")

    try:
        import bs4
    except ImportError:
        missing_deps.append("beautifulsoup4")

    if missing_deps:
        error_msg = f"缺少以下依赖库:\n{', '.join(missing_deps)}\n\n请使用以下命令安装:\npip install {' '.join(missing_deps)}"
        print(error_msg)
        return False

    return True


def find_resource_file(filename):
    """查找资源文件"""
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


def setup_application():
    """设置应用程序"""
    from PyQt6.QtWidgets import QApplication, QMessageBox
    from PyQt6.QtGui import QFont, QIcon

    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(APP_VERSION)
    app.setOrganizationName("MarkdownViewer")

    try:
        # 首先尝试加载1.ico作为程序主体图标
        icon_path = find_resource_file("1.ico")
        if not icon_path:
            # 如果1.ico不存在，尝试其他图标
            icon_files = ["md.ico", "md.png", "2.png"]
            for icon_file in icon_files:
                icon_path = find_resource_file(icon_file)
                if icon_path:
                    break

        if icon_path and os.path.exists(icon_path):
            icon = QIcon(icon_path)
            if not icon.isNull():
                app.setWindowIcon(icon)
    except Exception as e:
        print(f"无法加载图标: {e}")

    from config_manager import config_manager

    font_family = config_manager.get("editor.font_family", "Microsoft YaHei")
    font_size = config_manager.get("editor.font_size", 9)
    # 确保字体大小是正数
    font_size = max(8, font_size)
    font = QFont(font_family, font_size)
    app.setFont(font)

    return app


class SingleInstanceChecker:
    """单实例检查器"""

    def __init__(self, app_name):
        self.app_name = app_name
        self.socket = None
        self.server = None

    def is_another_instance_running(self):
        """检查是否有其他实例正在运行"""
        try:
            from PyQt6.QtNetwork import QLocalSocket, QLocalServer
            from PyQt6.QtCore import QTimer

            print(f"尝试连接到现有实例: {self.app_name}")
            self.socket = QLocalSocket()
            self.socket.connectToServer(self.app_name)
            is_connected = self.socket.waitForConnected(1000)
            print(f"连接结果: {is_connected}")

            if is_connected:
                print(f"检测到现有实例，准备发送文件路径")
                if len(sys.argv) > 1:
                    file_paths = [arg for arg in sys.argv[1:] if os.path.exists(arg)]
                    print(f"找到文件路径: {file_paths}")
                    if file_paths:
                        command = "OPEN_FILES:" + ";".join(file_paths)
                        print(f"发送命令: {command}")
                        self.socket.write(command.encode("utf-8"))
                        self.socket.flush()
                        self.socket.waitForBytesWritten(1000)
                        print("命令发送成功")
                self.socket.disconnectFromServer()
                print("已断开连接，退出当前实例")
                return True
            else:
                print(f"未检测到现有实例，创建新的服务器: {self.app_name}")
                self.server = QLocalServer()
                self.server.listen(self.app_name)
                self.server.newConnection.connect(self.handle_new_connection)
                print("服务器创建成功，等待连接")
                return False
        except Exception as e:
            print(f"检查实例错误: {e}")
            return False

    def handle_new_connection(self):
        """处理来自其他实例的连接"""
        print("收到新连接")
        from PyQt6.QtCore import QTimer

        try:
            socket = self.server.nextPendingConnection()
            print(f"获取到套接字: {socket}")
            if socket:
                print("等待读取数据")
                socket.waitForReadyRead(1000)
                print(f"可用字节数: {socket.bytesAvailable()}")

                if socket.bytesAvailable():
                    try:
                        print("开始读取数据")
                        data = socket.readAll().data().decode("utf-8")
                        print(f"收到数据: {data}")
                        if data.startswith("OPEN_FILES:"):
                            file_paths_str = data[11:]
                            file_paths = file_paths_str.split(";")
                            print(f"解析出文件路径: {file_paths}")
                            print("准备在主窗口中打开文件")
                            QTimer.singleShot(
                                100, lambda: self.open_files_in_main_window(file_paths)
                            )
                            print("已调度打开文件操作")
                    except Exception as e:
                        print(f"处理数据错误: {e}")

                print("断开连接并清理套接字")
                socket.disconnectFromServer()
                socket.deleteLater()
                print("连接处理完成")
        except Exception as e:
            print(f"处理新连接错误: {e}")

    def open_files_in_main_window(self, file_paths):
        """在主窗口中打开文件"""
        print(f"开始在主窗口中打开文件: {file_paths}")
        try:
            from PyQt6.QtWidgets import QApplication

            print("获取QApplication实例")
            app = QApplication.instance()
            print(f"QApplication实例: {app}")
            if hasattr(app, "main_window"):
                print("找到主窗口属性")
                main_window = app.main_window
                print(f"主窗口实例: {main_window}")
                for file_path in file_paths:
                    print(f"处理文件路径: {file_path}")
                    try:
                        if os.path.exists(file_path):
                            print(f"文件存在: {file_path}")
                            print("调用new_tab方法")
                            main_window.new_tab(file_path)
                            print("设置当前标签页索引")
                            main_window.tab_widget.setCurrentIndex(
                                main_window.tab_widget.count() - 1
                            )
                            # 确保窗口在最前面
                            print("确保窗口在最前面")
                            main_window.show()
                            main_window.raise_()
                            main_window.activateWindow()
                            print(f"文件打开成功: {file_path}")
                        else:
                            print(f"文件不存在: {file_path}")
                    except Exception as e:
                        print(f"打开文件错误 {file_path}: {e}")
            else:
                print("主窗口未找到")
        except Exception as e:
            print(f"打开文件到主窗口错误: {e}")
        print("打开文件操作完成")


def register_file_association():
    """注册文件关联"""
    if not WINREG_AVAILABLE:
        print("文件关联功能仅在Windows上可用")
        return False

    try:
        import winreg

        exe_path = sys.executable

        key_path = r".md"
        key = winreg.CreateKey(winreg.HKEY_CLASSES_ROOT, key_path)
        winreg.SetValue(key, "", winreg.REG_SZ, "MarkdownFile")
        winreg.CloseKey(key)

        key_path = r"MarkdownFile"
        key = winreg.CreateKey(winreg.HKEY_CLASSES_ROOT, key_path)
        winreg.SetValue(key, "", winreg.REG_SZ, "Markdown Document")

        icon_key = winreg.CreateKey(key, "DefaultIcon")
        # 尝试使用md.ico作为md文档的图标
        md_icon_path = find_resource_file("md.ico")
        if md_icon_path and os.path.exists(md_icon_path):
            winreg.SetValue(icon_key, "", winreg.REG_SZ, md_icon_path)
        else:
            # 如果md.ico不存在，使用exe自带图标
            winreg.SetValue(icon_key, "", winreg.REG_SZ, f"{exe_path},0")
        winreg.CloseKey(icon_key)

        command_key = winreg.CreateKey(key, r"shell\open\command")
        winreg.SetValue(command_key, "", winreg.REG_SZ, f'"{exe_path}" "%1"')
        winreg.CloseKey(command_key)

        winreg.CloseKey(key)

        print("文件关联注册成功")
        return True

    except Exception as e:
        print(f"文件关联注册失败: {e}")
        return False


def unregister_file_association():
    """注销文件关联"""
    if not WINREG_AVAILABLE:
        print("文件关联功能仅在Windows上可用")
        return False

    try:
        import winreg

        try:
            winreg.DeleteKey(
                winreg.HKEY_CLASSES_ROOT, r"MarkdownFile\shell\open\command"
            )
            winreg.DeleteKey(winreg.HKEY_CLASSES_ROOT, r"MarkdownFile\shell\open")
            winreg.DeleteKey(winreg.HKEY_CLASSES_ROOT, r"MarkdownFile\shell")
            winreg.DeleteKey(winreg.HKEY_CLASSES_ROOT, r"MarkdownFile\DefaultIcon")
            winreg.DeleteKey(winreg.HKEY_CLASSES_ROOT, r"MarkdownFile")
        except FileNotFoundError:
            pass

        try:
            winreg.DeleteKey(winreg.HKEY_CLASSES_ROOT, r".md")
        except FileNotFoundError:
            pass

        print("文件关联注销成功")
        return True

    except Exception as e:
        print(f"文件关联注销失败: {e}")
        return False


def check_file_association():
    """检查文件关联状态"""
    if not WINREG_AVAILABLE:
        print("文件关联功能仅在Windows上可用")
        return

    try:
        import winreg

        try:
            key = winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, r".md")
            value, _ = winreg.QueryValue(key, "")
            winreg.CloseKey(key)

            print(f"文件关联已注册: .md -> {value}")
        except FileNotFoundError:
            print("文件关联未注册")

    except Exception as e:
        print(f"检查文件关联失败: {e}")


def main():
    """主函数"""
    print("Starting Markdown Viewer...")
    if len(sys.argv) > 1:
        if sys.argv[1] == "--register":
            register_file_association()
            return 0
        elif sys.argv[1] == "--unregister":
            unregister_file_association()
            return 0
        elif sys.argv[1] == "--check-association":
            check_file_association()
            return 0
        elif sys.argv[1] == "--setup-venv":
            python_exe = setup_virtual_env()
            if python_exe:
                install_dependencies(python_exe)
            return 0
        elif sys.argv[1] == "--install-deps":
            install_dependencies()
            return 0

    print("Checking dependencies...")
    if not check_dependencies():
        # 尝试自动安装依赖
        print("尝试自动安装依赖...")
        if not install_dependencies():
            print("安装依赖失败，退出程序")
            return 1
    print("Dependencies checked successfully")

    print("Setting up application...")
    app = setup_application()
    print("Application setup completed")

    print("Checking for existing instances...")
    instance_checker = SingleInstanceChecker(APP_NAME)
    if instance_checker.is_another_instance_running():
        print("Another instance is running, exiting...")
        return 0
    print("No existing instances found")

    print("Importing MainWindow...")
    from main_window import MainWindow
    print("MainWindow imported successfully")

    print("Creating MainWindow instance...")
    main_window = MainWindow()
    app.main_window = main_window
    print("MainWindow created successfully")

    if len(sys.argv) > 1:
        print("Opening files from command line...")
        for file_path in sys.argv[1:]:
            if os.path.exists(file_path):
                main_window.new_tab(file_path)
                main_window.tab_widget.setCurrentIndex(
                    main_window.tab_widget.count() - 1
                )
        print("Files opened successfully")

    print("Showing main window...")
    main_window.show()
    print("Main window shown")

    print("Entering event loop...")
    result = app.exec()
    print(f"Event loop exited with code: {result}")

    return result


if __name__ == "__main__":
    sys.exit(main())
