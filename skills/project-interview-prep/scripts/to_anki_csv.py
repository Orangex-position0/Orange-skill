#!/usr/bin/env python3
"""
将面试题 Markdown 转换为 Anki 可导入的 CSV 格式

使用方法:
    python to_anki_csv.py input.md output.csv

Markdown 格式要求:
    ### Q序号: 问题
    **答案要点：**
    答案内容...

输出格式:
    "问题","答案","标签"
"""

import re
import csv
import sys
import argparse


def parse_markdown_to_anki(md_content, default_tag="面试题"):
    """
    解析 Markdown 内容，提取问题和答案

    Args:
        md_content: Markdown 文本内容
        default_tag: 默认标签

    Returns:
        list of (question, answer, tag) tuples
    """
    # 匹配问题和答案的正则表达式
    # 匹配 ### Q1: 问题标题 或 ### Q1: 问题标题\n**答案要点：**
    pattern = r'###\s*Q?\d*:?\s*(.+?)\n\*\*答案要点?\*\*:\s*\n((?:.*?\n)*?)(?=###\s*Q?\d*:|$)'

    questions = []
    current_tag = default_tag

    # 首先提取章节作为标签
    section_pattern = r'^##\s+(.+)$'
    lines = md_content.split('\n')

    for line in lines:
        match = re.match(section_pattern, line)
        if match:
            current_tag = match.group(1).strip()
            break

    # 提取问题和答案
    matches = re.findall(pattern, md_content, re.MULTILINE | re.DOTALL)

    for match in matches:
        question = match[0].strip()
        answer = match[1].strip()

        # 清理答案格式
        # 将 Markdown 列表转换为 HTML 或纯文本
        answer = clean_answer_format(answer)

        questions.append((question, answer, current_tag))

    return questions


def clean_answer_format(answer):
    """
    清理答案格式，转换为适合 Anki 显示的格式
    """
    # 移除多余的换行
    answer = re.sub(r'\n{3,}', '\n\n', answer)

    # 将 - 列表项转换为 <br>•
    answer = re.sub(r'^-\s+', '• ', answer, flags=re.MULTILINE)

    # 将数字列表保留
    # answer = re.sub(r'^(\d+)\.\s+', r'\1. ', answer, flags=re.MULTILINE)

    # 将换行符转换为 <br> 用于 Anki 显示
    answer = answer.replace('\n', '<br>')

    # 清理多余的 <br>
    answer = re.sub(r'<br>{3,}', '<br><br>', answer)

    return answer.strip()


def write_anki_csv(questions, output_file):
    """
    将问题写入 CSV 文件
    """
    with open(output_file, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f, quoting=csv.QUOTE_ALL)
        # 写入 BOM 以便 Excel 正确识别 UTF-8

        for question, answer, tag in questions:
            writer.writerow([question, answer, tag])

    print(f"已生成 {len(questions)} 道题目到 {output_file}")


def main():
    parser = argparse.ArgumentParser(
        description='将面试题 Markdown 转换为 Anki CSV 格式'
    )
    parser.add_argument('input', help='输入的 Markdown 文件路径')
    parser.add_argument('output', help='输出的 CSV 文件路径')
    parser.add_argument(
        '--tag',
        default='面试题',
        help='默认标签 (默认: 面试题)'
    )

    args = parser.parse_args()

    # 读取输入文件
    try:
        with open(args.input, 'r', encoding='utf-8') as f:
            md_content = f.read()
    except FileNotFoundError:
        print(f"错误: 找不到文件 {args.input}")
        sys.exit(1)

    # 解析并转换
    questions = parse_markdown_to_anki(md_content, args.tag)

    if not questions:
        print("警告: 未找到任何问题，请检查 Markdown 格式")
        print("预期格式: ### Q1: 问题\\n**答案要点：**\\n答案内容")
        sys.exit(1)

    # 写入输出文件
    write_anki_csv(questions, args.output)


if __name__ == '__main__':
    main()
