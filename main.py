import argparse # 命令行接口
import os
import json
from dotenv import load_dotenv
from colorama import init, Fore
from core.parser import smart_chunk_code
from core.llm_engine import scan_code_with_llm
from core.reporter import ReportGenerator

# 初始化终端颜色
init(autoreset=True)

# 加载 .env 里的环境变量
load_dotenv()


def main():
    parser = argparse.ArgumentParser(description="VulnSense - 基于 LLM 的自动化代码审计工具")
    parser.add_argument("-d", "--dir", required=True, help="需要扫描的源代码目录")
    parser.add_argument("-e", "--ext", default=".php, .java, .py", help="需要扫描的文件后缀，用逗号分隔")
    parser.add_argument("-o", "--output", default="reports/scan_result.json", help="报告输出路径")

    args = parser.parse_args()

    target_dir = args.dir
    extensions = tuple(args.ext.split(','))

    if not os.environ.get("OPENAI_API_KEY"):
        print(Fore.RED + "[!] 未检测到 API KEY，请在.env中配置OPENAI_API_KEY")
        return
    
    print(Fore.CYAN + f"[*] VulnSense 启动 | 目标目录：{target_dir} | 检查类型：{extensions}")

    all_vulnerabilities = []
    failed_scan_count = 0   # 记录扫描失败的代码块数量

    # 收集需要扫描的文件列表
    files_to_scan = []
    
    if os.path.isfile(target_dir):
        # 如果用户输入的是单个文件
        if target_dir.endswith(extensions):
            files_to_scan.append(target_dir)
    elif os.path.isdir(target_dir):
        # 如果用户输入的是目录
        for root, dirs, files in os.walk(target_dir):
            for file in files:
                if file.endswith(extensions):
                    files_to_scan.append(os.path.join(root, file))
    else:
        print(Fore.RED + f"[!] 错误: 找不到路径 {target_dir}")
        return

    # 开始遍历扫描
    for file_path in files_to_scan:
        print(Fore.YELLOW + f"[-] 正在扫描: {file_path}")
        
        chunks = smart_chunk_code(file_path) # 调用 core/parser.py 里的函数
        for chunk in chunks:
            result = scan_code_with_llm(chunk['code']) # 调用 core/llm_engine.py 里的函数
            
            # 处理 API 彻底失败的情况
            if result and result.get("error"):
                failed_scan_count += 1
                print(Fore.RED + f"   [!] 扫描中断: 无法完成对 {chunk['block_name']} 的分析。")
                continue    # 跳过该块继续扫描

            if result and result.get("has_vulnerability"):
                for vuln in result['vulnerabilities']:
                    vuln_info = {
                        "file": file_path,
                        "block": chunk['block_name'],
                        "type": vuln['type'],
                        "severity": vuln['severity'],
                        "reason": vuln['reason'],
                        "suggestion": vuln['fix_suggestion']
                    }
                    all_vulnerabilities.append(vuln_info)
                    print(Fore.RED + f"   [!] 发现高危: {vuln['type']} ({vuln['severity']})")


    reporter = ReportGenerator(args.output)

    # 区分“彻底安全”和“扫描失败”
    if all_vulnerabilities:
        json_file = reporter.export_to_json(all_vulnerabilities)
        md_file = reporter.export_to_markdown(all_vulnerabilities)
        print(Fore.GREEN + f"[+] JSON 漏洞报告已生成: {json_file}")
        print(Fore.GREEN + f"[+] Markdown 漏洞报告已生成: {md_file}")
    elif failed_scan_count > 0:
        # 如果既没有扫出漏洞，又有失败的，说明存在漏报风险
        print(Fore.YELLOW + f"\n[!] 扫描结束。未发现漏洞，但有 {failed_scan_count} 个代码块因网络/API原因扫描失败。")
        print(Fore.YELLOW + f"[!] 请检查 API Key 额度或网络环境后重试，当前结果不保证 100% 安全。")
    else:
        # 只有在0漏洞且0失败的情况下，才恭喜安全
        reporter.export_to_json([])
        reporter.export_to_markdown([])
        print(Fore.GREEN + "\n[+] 恭喜！代码扫描完成，未发现明显安全漏洞。")
    


if __name__ == "__main__":
    main()