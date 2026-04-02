#!/usr/bin/env python3
"""
Markdown 批量转 Word 工具
递归扫描目录下的所有 .md 文件并转换为 .docx 格式

依赖安装:
    pip install pypandoc python-docx

系统依赖:
    需要安装 pandoc: https://pandoc.org/installing.html
"""

import os
import sys
import argparse
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

try:
    import pypandoc
except ImportError:
    print("请先安装 pypandoc: pip install pypandoc")
    sys.exit(1)


def convert_md_to_docx(md_path: Path, output_dir: Path = None, root_dir: Path = None, keep_structure: bool = False) -> bool:
    """
    将单个 Markdown 文件转换为 Word 文档

    Args:
        md_path: Markdown 文件路径
        output_dir: 输出目录，默认为源文件所在目录
        keep_structure: 是否保持目录结构（默认 False，所有文件输出到同一目录）

    Returns:
        转换是否成功
    """
    try:
        # 确定输出路径
        if output_dir is None:
            output_path = md_path.with_suffix('.docx')
        else:
            if keep_structure and root_dir:
                # 保持相对路径结构
                relative_path = md_path.parent.relative_to(root_dir)
                target_dir = output_dir / relative_path
            else:
                # 所有文件输出到同一目录
                target_dir = output_dir

            target_dir.mkdir(parents=True, exist_ok=True)
            output_path = target_dir / (md_path.stem + '.docx')

        # 跳过已存在的文件
        if output_path.exists():
            print(f"  跳过 (已存在): {output_path}")
            return True

        print(f"  转换: {md_path} -> {output_path}")

        # 使用 pypandoc 转换
        pypandoc.convert_file(
            str(md_path),
            'docx',
            outputfile=str(output_path),
            extra_args=['--extract-media=.', '--wrap=none']
        )

        return True

    except Exception as e:
        print(f"  错误: 转换失败 {md_path}: {e}")
        return False


def find_md_files(root_dir: Path, exclude_dirs: list = None) -> list:
    """
    递归查找所有 Markdown 文件

    Args:
        root_dir: 根目录
        exclude_dirs: 排除的目录列表

    Returns:
        Markdown 文件路径列表
    """
    if exclude_dirs is None:
        exclude_dirs = []

    md_files = []

    for path in root_dir.rglob('*.md'):
        # 检查是否在排除目录中
        if any(excluded in path.parts for excluded in exclude_dirs):
            continue
        md_files.append(path)

    return sorted(md_files)


def batch_convert(
    root_dir: str,
    output_dir: str = None,
    exclude_dirs: list = None,
    max_workers: int = 4,
    keep_structure: bool = True
):
    """
    批量转换目录下的 Markdown 文件

    Args:
        root_dir: 要扫描的根目录
        output_dir: 输出目录
        exclude_dirs: 排除的目录列表
        max_workers: 最大并发数
        keep_structure: 是否保持目录结构
    """
    root_path = Path(root_dir).resolve()

    if not root_path.exists():
        print(f"错误: 目录不存在 {root_path}")
        return

    # 设置输出目录
    if output_dir:
        output_path = Path(output_dir).resolve()
        output_path.mkdir(parents=True, exist_ok=True)
    else:
        output_path = None

    # 查找所有 MD 文件
    print(f"\n扫描目录: {root_path}")
    md_files = find_md_files(root_path, exclude_dirs or [])

    if not md_files:
        print("未找到 Markdown 文件")
        return

    print(f"找到 {len(md_files)} 个 Markdown 文件\n")

    # 统计
    success_count = 0
    fail_count = 0

    # 并发转换
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(
                convert_md_to_docx,
                md_file,
                output_path,
                root_path,
                keep_structure
            ): md_file
            for md_file in md_files
        }

        for future in as_completed(futures):
            if future.result():
                success_count += 1
            else:
                fail_count += 1

    # 输出结果
    print(f"\n{'='*50}")
    print(f"转换完成!")
    print(f"  成功: {success_count}")
    print(f"  失败: {fail_count}")
    print(f"{'='*50}")


def main():
    parser = argparse.ArgumentParser(
        description='批量将 Markdown 文件转换为 Word 文档',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 转换当前目录下的所有 MD 文件（原地生成 DOCX）
  python md2word.py .

  # 指定输出目录（所有文件输出到同一目录）
  python md2word.py ./docs -o ./output

  # 排除特定目录
  python md2word.py . --exclude node_modules .git

  # 保持原有目录结构
  python md2word.py ./docs -o ./output --keep-structure
        """
    )

    parser.add_argument(
        'directory',
        help='要扫描的目录路径'
    )
    parser.add_argument(
        '-o', '--output',
        help='输出目录（默认原地生成）'
    )
    parser.add_argument(
        '-e', '--exclude',
        nargs='+',
        default=['node_modules', '.git', '__pycache__', 'venv', '.venv'],
        help='排除的目录（默认: node_modules .git __pycache__ venv .venv）'
    )
    parser.add_argument(
        '-w', '--workers',
        type=int,
        default=4,
        help='并发数（默认: 4）'
    )
    parser.add_argument(
        '--keep-structure',
        action='store_true',
        help='保持目录结构（默认所有文件输出到同一目录）'
    )

    args = parser.parse_args()

    batch_convert(
        root_dir=args.directory,
        output_dir=args.output,
        exclude_dirs=args.exclude,
        max_workers=args.workers,
        keep_structure=args.keep_structure
    )


if __name__ == '__main__':
    main()