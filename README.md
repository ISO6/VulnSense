# 🛡️ VulnSense : LLM-Driven Code Security Auditor

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![AI](https://img.shields.io/badge/AI-LLM_Powered-orange.svg)

**VulnSense** 是一款基于大语言模型（LLM）的轻量级、自动化 SDLC 代码审计辅助工具。它通过智能代码切片（Smart Chunking）结合精准的 Prompt Engineering，协助安全研究员和开发者在代码提交阶段快速发现潜在的 Web 漏洞（如 SQLi, XSS, SSRF, RCE 等）。

## ✨ 核心特性 (Features)
- 🧠 **基于语义的污点分析**：突破传统 SAST 工具正则匹配误报率高的痛点，依靠 LLM 理解代码逻辑与数据流。
- ✂️ **智能代码切片**：内置针对 PHP, Java, Python 的轻量级切片引擎，解决大模型 Token 上下文窗口限制。
- 🔄 **SDLC 自动化集成**：支持通过 CLI 方式无缝接入 GitHub Actions / GitLab CI。
- 📝 **结构化修复建议**：不仅发现漏洞，同时以 JSON 格式输出修复后的安全代码示例。

## 🚀 快速开始 (Quick Start)

### 1. 安装依赖
```bash
git clone https://github.com/YourUsername/VulnSense.git
cd VulnSense
pip install -r requirements.txt
```

### 2. 测试案例
```
# 扫描dvwa（只扫描SQL注入，一次性扫描整个文件大模型会因为高并发而报错）

# -d 指定 DVWA 的 SQL 注入目录
# -e 指定只扫描 .php 文件
# -o 指定报告输出位置
python main.py -d ./tests/demo_vuln.php -e .php -o reports/demo_report.json
```