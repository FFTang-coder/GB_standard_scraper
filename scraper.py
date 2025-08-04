from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.chrome.service import Service
from bs4 import BeautifulSoup
import time
import logging
import os
import sys
import platform
import subprocess
import requests
import zipfile
import shutil

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("scraper.log"),
        logging.StreamHandler()
    ]
)

def get_chrome_version():
    """获取Chrome浏览器版本"""
    system = platform.system()
    try:
        if system == "Windows":
            import winreg
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Google\Chrome\BLBeacon")
            version, _ = winreg.QueryValueEx(key, "version")
            return version
        elif system == "Darwin":  # macOS
            process = subprocess.Popen(
                ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--version"],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE
            )
            out, _ = process.communicate()
            version = out.decode("utf-8").strip().split(" ")[-1]
            return version
        elif system == "Linux":
            process = subprocess.Popen(
                ["google-chrome", "--version"],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE
            )
            out, _ = process.communicate()
            version = out.decode("utf-8").strip().split(" ")[-1]
            return version
    except Exception as e:
        logging.warning(f"无法获取Chrome版本: {str(e)}")
    return None

def download_chromedriver():
    """下载与当前Chrome版本匹配的ChromeDriver"""
    try:
        # 创建drivers目录
        os.makedirs("drivers", exist_ok=True)
        
        # 获取Chrome版本
        chrome_version = get_chrome_version()
        if not chrome_version:
            logging.warning("无法获取Chrome版本，将尝试下载最新的ChromeDriver")
            chrome_version = "latest"
        else:
            logging.info(f"检测到Chrome版本: {chrome_version}")
            # 只保留主版本号
            chrome_version = chrome_version.split(".")[0]
            logging.info(f"使用主版本号: {chrome_version}")
        
        # 确定操作系统和架构
        system = platform.system().lower()
        arch = platform.machine().lower()
        
        # 映射到ChromeDriver下载URL中使用的平台标识符
        platform_map = {
            "darwin": "mac" if "arm" not in arch else "mac_arm64",
            "windows": "win32",
            "linux": "linux64"
        }
        
        platform_id = platform_map.get(system, "linux64")
        
        # 构建下载URL
        if chrome_version == "latest":
            url = f"https://chromedriver.storage.googleapis.com/LATEST_RELEASE"
            response = requests.get(url)
            if response.status_code == 200:
                version = response.text.strip()
                download_url = f"https://chromedriver.storage.googleapis.com/{version}/chromedriver_{platform_id}.zip"
            else:
                logging.error("无法获取最新的ChromeDriver版本")
                return None
        else:
            # 获取与Chrome主版本匹配的最新ChromeDriver版本
            url = f"https://chromedriver.storage.googleapis.com/LATEST_RELEASE_{chrome_version}"
            response = requests.get(url)
            if response.status_code == 200:
                version = response.text.strip()
                download_url = f"https://chromedriver.storage.googleapis.com/{version}/chromedriver_{platform_id}.zip"
            else:
                logging.error(f"无法获取Chrome {chrome_version}对应的ChromeDriver版本")
                return None
        
        # 下载ChromeDriver
        logging.info(f"正在下载ChromeDriver {version}...")
        response = requests.get(download_url, stream=True)
        if response.status_code != 200:
            logging.error(f"下载ChromeDriver失败: HTTP {response.status_code}")
            return None
        
        # 保存zip文件
        zip_path = os.path.join("drivers", "chromedriver.zip")
        with open(zip_path, "wb") as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        # 解压zip文件
        with zipfile.ZipFile(zip_path, "r") as zip_ref:
            zip_ref.extractall("drivers")
        
        # 删除zip文件
        os.remove(zip_path)
        
        # 设置可执行权限
        driver_name = "chromedriver.exe" if system == "windows" else "chromedriver"
        driver_path = os.path.join("drivers", driver_name)
        
        if system != "windows":
            os.chmod(driver_path, 0o755)
        
        logging.info(f"ChromeDriver已下载并配置: {driver_path}")
        return driver_path
    
    except Exception as e:
        logging.error(f"下载ChromeDriver时出错: {str(e)}")
        return None

def collect_scholar_info(article_titles, headless_mode=False):
    """
    从Google Scholar收集文章信息。
    Args:
        article_titles: 文章标题列表
        headless_mode: 是否使用无头模式运行浏览器
    Returns:
        一个列表，包含每篇文章的信息字典
    """
    article_results = []
    driver = None
    
    try:
        # 检查ChromeDriver是否存在，不存在则下载
        driver_path = None
        system = platform.system().lower()
        driver_name = "chromedriver.exe" if system == "windows" else "chromedriver"
        
        # 检查当前目录和drivers目录
        possible_paths = [
            os.path.join(os.getcwd(), driver_name),
            os.path.join(os.getcwd(), "drivers", driver_name)
        ]
        
        for path in possible_paths:
            if os.path.exists(path) and os.access(path, os.X_OK if system != "windows" else os.F_OK):
                driver_path = path
                break
        
        # 如果没有找到ChromeDriver，则下载
        if not driver_path:
            logging.info("未找到ChromeDriver，正在尝试下载...")
            driver_path = download_chromedriver()
            
            if not driver_path:
                logging.error("无法下载ChromeDriver，请手动安装")
                return []
        
        options = webdriver.ChromeOptions()
        # 根据参数决定是否启用无头模式
        if headless_mode:
            options.add_argument('--headless')
            logging.info("已启用无头模式")
        
        options.add_argument('--disable-gpu')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        
        try:
            # 设置ChromeDriver路径
            service = Service(executable_path=driver_path)
            
            # 初始化浏览器
            driver = webdriver.Chrome(service=service, options=options)
            logging.info("Chrome浏览器初始化成功")
        except Exception as e:
            logging.error(f"初始化Chrome浏览器失败: {str(e)}")
            print(f"\n初始化Chrome浏览器失败: {str(e)}")
            print("可能的原因:")
            print("1. ChromeDriver版本与Chrome浏览器版本不匹配")
            print("2. Chrome浏览器未正确安装")
            print("3. 系统权限问题")
            print("\n尝试解决方案:")
            print("1. 确保Chrome浏览器已正确安装")
            print("2. 删除'drivers'目录，让程序重新下载ChromeDriver")
            print("3. 手动下载与您的Chrome版本匹配的ChromeDriver")
            raise
        
        for i, article_title in enumerate(article_titles):
            logging.info(f"处理第 {i+1}/{len(article_titles)} 篇文章: {article_title}")
            
            try:
                # 访问搜索页面
                driver.get("https://xueshu.aigrogu.com/")
                
                # 等待搜索框出现并输入标题
                search_box = WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.NAME, "q"))
                )
                search_box.clear()
                search_box.send_keys(article_title)
                search_box.submit()
                
                # 等待搜索结果加载
                time.sleep(3)
                
                # 使用 BeautifulSoup 解析页面
                page_source = driver.page_source
                soup = BeautifulSoup(page_source, 'html.parser')
                
                # 提取搜索结果
                results = soup.find_all('div', class_='gs_ri')
                
                if not results:
                    logging.warning(f"未找到文章: {article_title}")
                    article_results.append({
                        'title': article_title,
                        'link': None,
                        'citation_GBT': "未找到相关文献"
                    })
                    continue
                
                # 处理第一个搜索结果
                result = results[0]
                title_element = result.find('h3', class_='gs_rt')
                title = title_element.text if title_element else "标题未找到"
                
                link_element = title_element.find('a') if title_element else None
                link = link_element['href'] if link_element and 'href' in link_element.attrs else "链接未找到"
                
                article_info = {'title': title, 'link': link}
                
                try:
                    # 点击引用按钮
                    cite_button = WebDriverWait(driver, 5).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, "a.gs_or_cit.gs_or_btn.gs_nph"))
                    )
                    cite_button.click()
                    
                    # 等待引用窗口出现
                    WebDriverWait(driver, 5).until(
                        EC.presence_of_element_located((By.ID, "gs_citt"))
                    )
                    
                    time.sleep(2)  # 给页面一点时间加载引用内容
                    
                    # 提取GB/T引用格式
                    new_page_source = driver.page_source
                    new_soup = BeautifulSoup(new_page_source, 'html.parser')
                    gb_citation_element = new_soup.select_one('#gs_citt > table > tbody > tr:nth-child(1) > td:nth-child(2) > div')
                    
                    if gb_citation_element:
                        article_info['citation_GBT'] = gb_citation_element.text.strip()
                    else:
                        article_info['citation_GBT'] = "未能找到GB/T 7714引用"
                        
                except (TimeoutException, NoSuchElementException) as e:
                    logging.error(f"获取引用时出错: {str(e)}")
                    article_info['citation_GBT'] = "获取引用时出错"
                
                article_results.append(article_info)
                logging.info(f"成功处理文章: {title}")
                
                # 在请求之间添加延迟，避免被封IP
                time.sleep(2)
                
            except Exception as e:
                logging.error(f"处理文章时出错: {article_title}, 错误: {str(e)}")
                article_results.append({
                    'title': article_title,
                    'link': None,
                    'citation_GBT': f"处理出错: {str(e)}"
                })
    
    except Exception as e:
        logging.error(f"初始化浏览器时出错: {str(e)}")
    
    finally:
        # 关闭浏览器
        if driver:
            driver.quit()
            logging.info("浏览器已关闭")
    
    return article_results
