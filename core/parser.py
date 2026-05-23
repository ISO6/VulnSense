# 能够识别 .java 和 .php文件的代码解析

import os
import re

def smart_chunk_code(file_path):
    """
    智能切片：根据不同语言提取核心代码块
    这里使用正则粗略提取函数/代码块，
    或者对于小文件直接返回全文（大模型能看懂小文件的全局上下文）
    """
    chunks = []
    ext = os.path.splitext(file_path)[1].lower()

    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    lines = content.split('\n')

    # 策略1：如果代码少于 300 行，直接将整个文件作为一个 Chunk 送给大模型
    if len(lines) < 300:
        return [{"block_name": "Full_File", "code": content}]
    
    # 策略2：代码大于 300 行时， 按方法/类的大括号切分
    if ext == '.java':
        # 匹配 public、void、getUser()等特征
        java_method_pattern = re.compile(r'(public|protected|private|static|\s) +[\w\<\>\[\]]+\s+(\w+) *\([^\)]*\) *(\{?|[^;])')

        window_size = 200
        overlap = 50
        for i in range(0, len(lines), window_size - overlap):
            chunk_lines = lines[i:i + window_size]
            chunks.append({
                "block_name": f"Lines_{i}_{i+len(chunk_lines)}",
                "code": "\n".join(chunk_lines)
            })

    elif ext == '.php':
        # 提取 <?php ... ?> 之间的代码
        php_blocks = re.findall(r'<\?php(.*?)\?>', content, re.DOTALL | re.IGNORECASE)
        for idx, block in enumerate(php_blocks):
            chunks.append({
                "block_name": f"PHP_Block_{idx}",
                "code": block
            })

    return chunks