# 贡献指南

感谢您对Markdown Viewer项目的关注和支持！我们欢迎各种形式的贡献，包括但不限于：

- 报告问题
- 提出新功能建议
- 提交代码改进
- 完善文档
- 帮助测试

## 报告问题

如果您发现了bug或有任何问题，请在GitHub上提交Issue。提交时请包含以下信息：

1. 问题描述：清晰、简洁地描述您遇到的问题
2. 复现步骤：详细说明如何复现问题
3. 预期行为：描述您期望的正常行为
4. 实际行为：描述实际发生的行为
5. 环境信息：包括操作系统版本、Python版本、Markdown Viewer版本等
6. 相关截图：如果可能，提供相关截图
7. 错误日志：如果有错误日志，请提供

## 提出新功能建议

如果您有新功能的想法，请在GitHub上提交Issue，并标记为"feature request"。提交时请包含以下信息：

1. 功能描述：清晰、简洁地描述您建议的功能
2. 功能用途：说明该功能的用途和价值
3. 实现思路：如果您有实现思路，请分享
4. 相关参考：如果有相关的参考资料，请提供

## 提交代码改进

如果您想直接贡献代码，请按照以下步骤操作：

1. **Fork 仓库**：在GitHub上Fork本项目到您自己的账号
2. **克隆仓库**：将Fork后的仓库克隆到本地
   ```bash
   git clone https://github.com/your-username/markdown-viewer.git
   cd markdown-viewer
   ```
3. **创建分支**：创建一个新的分支来开发您的功能或修复
   ```bash
   git checkout -b feature/your-feature-name
   # 或
   git checkout -b fix/your-bug-fix
   ```
4. **开发代码**：实现您的功能或修复
5. **测试代码**：确保您的代码通过所有测试
6. **提交代码**：提交您的代码，使用清晰的提交信息
   ```bash
   git add .
   git commit -m "Add: 描述您的更改"
   ```
7. **推送代码**：将您的分支推送到GitHub
   ```bash
   git push origin feature/your-feature-name
   ```
8. **创建Pull Request**：在GitHub上创建Pull Request，描述您的更改

## 代码规范

- 代码风格：遵循PEP 8代码风格
- 命名规范：使用清晰、描述性的变量和函数名
- 注释：为复杂的代码添加注释
- 测试：为新功能添加测试

## 开发环境设置

1. 克隆仓库：
   ```bash
   git clone https://github.com/markdown-viewer/markdown-viewer.git
   cd markdown-viewer
   ```

2. 创建虚拟环境：
   ```bash
   python -m venv venv
   ```

3. 激活虚拟环境：
   - Windows: `venv\Scripts\activate`
   - Linux/Mac: `source venv/bin/activate`

4. 安装依赖：
   ```bash
   pip install -r requirements.txt
   ```

5. 运行测试：
   ```bash
   python -m unittest discover tests
   ```

## 沟通渠道

- GitHub Issues：用于报告问题和提出建议
- GitHub Discussions：用于讨论项目相关的话题
- Email：contact@markdownviewer.com

感谢您的贡献！
