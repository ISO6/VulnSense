import json
import os
from datetime import datetime

class ReportGenerator:
    def __init__(self, output_path):
        self.output_path = output_path
        # 确保输出目录存在
        output_dir = os.path.dirname(self.output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)

    def export_to_json(self, vulnerabilities):
        """导出为标准化 JSON 格式，方便与其他 CI/CD 工具对接"""
        report_data = {
            "scan_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "total_vulnerabilities": len(vulnerabilities),
            "vulnerabilities": vulnerabilities
        }
        with open(self.output_path, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, ensure_ascii=False, indent=4)
        return self.output_path

    def export_to_markdown(self, vulnerabilities):
        """导出为 Markdown 格式，方便人类阅读和贴入 GitHub/Wiki"""
        # 如果用户指定的是 .json 结尾，我们自动换成 .md
        md_path = self.output_path.rsplit('.', 1)[0] + '.md'
        
        md_content = f"# 🛡️ VulnSense 安全审计报告\n\n"
        md_content += f"**扫描时间**: `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`\n"
        md_content += f"**发现漏洞总数**: `{len(vulnerabilities)}`\n\n"
        md_content += "---\n\n"

        if not vulnerabilities:
            md_content += "🎉 恭喜！本次扫描未发现明显安全漏洞。\n"
        else:
            for idx, vuln in enumerate(vulnerabilities, 1):
                # 根据严重程度设置颜色标识（Markdown emoji）
                severity_icon = "🔴" if vuln['severity'].lower() == 'high' else "🟠" if vuln['severity'].lower() == 'medium' else "🟡"
                
                md_content += f"### {idx}. {severity_icon} [{vuln['severity']}] {vuln['type']}\n\n"
                md_content += f"- **存在风险的文件**: `{vuln['file']}`\n"
                md_content += f"- **存在风险的代码块**: `{vuln['block']}`\n\n"
                md_content += f"**🔍 漏洞成因分析**:\n> {vuln['reason']}\n\n"
                md_content += f"**💡 修复建议**:\n{vuln['suggestion']}\n\n"
                md_content += "---\n\n"

        with open(md_path, 'w', encoding='utf-8') as f:
            f.write(md_content)
        return md_path