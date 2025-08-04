#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import logging
import subprocess
import importlib.util
import argparse

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("batch_process.log"),
        logging.StreamHandler()
    ]
)

def read_article_titles(file_path):
    """
    从文件中读取文章标题列表
    Args:
        file_path: 包含文章标题的文件路径，每行一个标题
    Returns:
        文章标题列表
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            # 读取所有行并去除空行和前后空白
            titles = [line.strip() for line in f if line.strip()]
        return titles
    except Exception as e:
        logging.error(f"读取文件 {file_path} 时出错: {str(e)}")
        return []

def save_results(results, output_file):
    """
    将结果保存到文件
    Args:
        results: 文章信息列表
        output_file: 输出文件路径
    """
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("# 文献引用列表 (GB/T 7714格式)\n\n")
            for i, result in enumerate(results):
                f.write(f"## {i+1}. {result['title']}\n")
                f.write(f"- 链接: {result['link']}\n")
                f.write(f"- GB/T引用: {result['citation_GBT']}\n\n")
        logging.info(f"结果已保存到 {output_file}")
    except Exception as e:
        logging.error(f"保存结果到 {output_file} 时出错: {str(e)}")

def show_progress_bar(iteration, total, prefix='', suffix='', length=50, fill='█'):
    """
    显示进度条
    Args:
        iteration: 当前迭代次数
        total: 总迭代次数
        prefix: 前缀字符串
        suffix: 后缀字符串
        length: 进度条长度
        fill: 进度条填充字符
    """
    percent = ("{0:.1f}").format(100 * (iteration / float(total)))
    filled_length = int(length * iteration // total)
    bar = fill * filled_length + '-' * (length - filled_length)
    print(f'\r{prefix} |{bar}| {percent}% {suffix}', end='\r')
    if iteration == total: 
        print()

def check_dependencies():
    """检查必要的依赖项是否已安装"""
    required_packages = ['selenium', 'beautifulsoup4', 'requests']
    missing_packages = []
    
    for package in required_packages:
        if importlib.util.find_spec(package) is None:
            missing_packages.append(package)
    
    return missing_packages

def install_package(package):
    """尝试安装单个包"""
    try:
        print(f"正在安装 {package}...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
        return True
    except Exception as e:
        print(f"使用pip安装 {package} 失败: {str(e)}")
        return False

def main():
    """主函数"""
    # 解析命令行参数
    parser = argparse.ArgumentParser(description="批量文献引用格式转换工具")
    parser.add_argument("input_file", nargs="?", help="包含文章标题的输入文件，每行一个标题")
    parser.add_argument("output_file", nargs="?", default="results.md", help="输出文件路径 (默认: results.md)")
    parser.add_argument("--headless", action="store_true", help="使用无头模式运行浏览器（不显示浏览器窗口）")
    parser.add_argument("--version", action="version", version="1.0.0", help="显示版本信息")
    
    args = parser.parse_args()
    
    if not args.input_file:
        parser.print_help()
        return
    
    print("\n批量文献引用格式转换工具")
    print("=" * 40)
    
    # 检查依赖项
    missing_packages = check_dependencies()
    if missing_packages:
        print(f"检测到缺失的依赖项: {', '.join(missing_packages)}")
        print("这些包是程序运行所必需的。")
        
        choice = input("是否尝试自动安装这些依赖项? (y/n): ")
        if choice.lower() == 'y':
            all_installed = True
            for package in missing_packages:
                if not install_package(package):
                    all_installed = False
                    print(f"无法自动安装 {package}，请手动安装:")
                    print(f"  pip install {package}")
            
            if not all_installed:
                print("\n请安装所有必要的依赖项后再运行程序")
                return
        else:
            print("\n请手动安装以下依赖项后再运行程序:")
            for package in missing_packages:
                print(f"  pip install {package}")
            return
    
    # 在依赖项检查通过后导入
    try:
        from scraper import collect_scholar_info
    except ImportError as e:
        print(f"导入模块失败: {str(e)}")
        print("请确保所有依赖项已正确安装")
        return
    
    input_file = args.input_file
    output_file = args.output_file
    headless_mode = args.headless
    
    # 检查输入文件是否存在
    if not os.path.exists(input_file):
        logging.error(f"输入文件 {input_file} 不存在")
        print(f"错误: 输入文件 {input_file} 不存在")
        return
    
    # 读取文章标题
    print(f"从 {input_file} 读取文章标题...")
    article_titles = read_article_titles(input_file)
    
    if not article_titles:
        logging.error("没有找到有效的文章标题")
        print("错误: 没有找到有效的文章标题")
        return
    
    print(f"找到 {len(article_titles)} 篇文章标题")
    
    # 收集文章信息
    print("\n开始收集文章信息...")
    print("注意: 此过程可能需要几分钟，取决于文章数量和网络状况")
    print("处理过程中会自动打开Chrome浏览器，请勿关闭\n")
    
    try:
        results = collect_scholar_info(article_titles, headless_mode)
        
        # 保存结果
        if results:
            save_results(results, output_file)
            print(f"\n处理完成! 结果已保存到 {output_file}")
            print(f"成功处理 {len([r for r in results if 'citation_GBT' in r and '未找到' not in r['citation_GBT']])} 篇文章")
            print(f"处理失败 {len([r for r in results if 'citation_GBT' not in r or '未找到' in r['citation_GBT']])} 篇文章")
        else:
            print("\n处理失败! 未能获取任何文章信息")
    except KeyboardInterrupt:
        print("\n处理已被用户中断")
    except Exception as e:
        logging.error(f"处理过程中出错: {str(e)}")
        print(f"\n处理过程中出错: {str(e)}")
        print("详细错误信息请查看日志文件 batch_process.log")

if __name__ == "__main__":
    main()