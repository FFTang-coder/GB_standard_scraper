# GB/T 7714 文献引用格式批量转换工具

这个工具可以批量将学术文献标题转换为GB/T 7714引用格式。它使用爬虫技术从学术搜索引擎获取文献信息，并提取符合GB/T 7714标准的引用格式。

## 功能特点

- 批量处理多篇文献标题
- 自动从学术搜索引擎获取文献信息
- 提取GB/T 7714格式的引用
- 生成结构化的Markdown格式结果文件
- 详细的日志记录，便于排查问题
- **自动安装所需依赖**
- **自动下载与Chrome浏览器匹配的ChromeDriver**
- **进度显示和错误处理**

## 环境要求

- Python 3.6+
- Chrome浏览器

## 安装

### 自动安装（推荐）

程序会在运行时检测并提示安装所需的依赖项：
- selenium - 用于浏览器自动化
- beautifulsoup4 - 用于解析HTML
- requests - 用于下载ChromeDriver

同时，程序会自动下载与您的Chrome浏览器版本匹配的ChromeDriver。

### 手动安装

如果自动安装失败，您可以手动安装依赖项：

```bash
# 安装所需的Python包
pip install selenium beautifulsoup4 requests

# 下载ChromeDriver
# 请访问 https://chromedriver.chromium.org/downloads 下载与您的Chrome浏览器版本匹配的ChromeDriver
# 下载后解压，并将chromedriver可执行文件放在项目根目录或drivers目录下
```

## 使用方法

1. 准备一个包含文献标题的文本文件，每行一个标题，例如`example_papers.txt`

2. 运行主程序：

```bash
python main.py example_papers.txt results.md
```

参数说明：
- 第一个参数：输入文件路径（必需）
- 第二个参数：输出文件路径（可选，默认为`results.md`）
- `--headless`：使用无头模式运行浏览器（不显示浏览器窗口），适用于服务器环境
- `--help`：显示帮助信息
- `--version`：显示版本信息

示例：
```bash
# 基本用法
python main.py example_papers.txt

# 指定输出文件
python main.py example_papers.txt my_citations.md

# 使用无头模式（不显示浏览器窗口）
python main.py example_papers.txt --headless
```

3. 程序会自动处理每篇文献，并将结果保存到指定的输出文件中

## 示例

输入文件`example_papers.txt`内容：
```
Machine learning: Trends, perspectives, and prospects
Deep learning: methods and applications
Attention is all you need
```

运行命令：
```bash
python main.py example_papers.txt results.md
```

输出文件`results.md`将包含每篇文献的GB/T 7714格式引用。

## 注意事项

- 程序运行过程中会打开Chrome浏览器，请勿关闭
- 如果需要在无界面环境运行，可以在`scraper.py`中取消注释`options.add_argument('--headless')`
- 程序会生成日志文件`scraper.log`和`batch_process.log`，记录运行过程中的信息
- 为避免被搜索引擎封IP，程序会在请求之间添加延迟

## 故障排除

### 依赖项安装问题

1. **pip不可用**
   
   如果遇到"No module named pip"错误，请尝试以下方法：
   ```bash
   # 方法1：使用系统包管理器安装pip
   # 在Debian/Ubuntu系统上
   sudo apt-get install python3-pip
   
   # 方法2：使用easy_install安装pip
   easy_install pip
   
   # 方法3：手动安装pip
   curl https://bootstrap.pypa.io/get-pip.py -o get-pip.py
   python get-pip.py
   ```

2. **权限问题**
   
   如果安装时遇到权限错误，请尝试：
   ```bash
   pip install --user selenium beautifulsoup4 requests
   ```

### ChromeDriver问题

1. **ChromeDriver版本不匹配**
   
   如果程序无法自动下载正确版本的ChromeDriver，请：
   - 删除`drivers`目录，让程序重新尝试下载
   - 手动从[ChromeDriver官网](https://chromedriver.chromium.org/downloads)下载与Chrome浏览器版本匹配的ChromeDriver
   - 将下载的ChromeDriver解压并放在项目根目录或`drivers`目录下

2. **Chrome浏览器未找到**
   
   确保Chrome浏览器已正确安装，并且可以从命令行启动：
   ```bash
   # 在Windows上
   "C:\Program Files\Google\Chrome\Application\chrome.exe" --version
   
   # 在macOS上
   "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --version
   
   # 在Linux上
   google-chrome --version
   ```

### 运行问题

1. **搜索结果不准确**
   
   尝试提供更完整、准确的文献标题，包括作者信息可能会提高搜索准确性。

2. **程序运行缓慢**
   
   这是正常现象，因为程序需要等待页面加载和处理。如果您有大量文献需要处理，建议分批进行。

3. **网络连接问题**
   
   确保您的网络连接稳定，并且可以访问学术搜索引擎。如果您的网络使用代理，可能需要在Chrome选项中配置代理设置。
