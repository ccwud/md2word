# Markdown 批量转 Word 工具

递归扫描目录下的所有 `.md` 文件并批量转换为 `.docx` 格式。

## 安装

### 1. 安装 Pandoc

**Windows:**
```bash
# 使用 Chocolatey
choco install pandoc

# 或从官网下载安装包
# https://github.com/jgm/pandoc/releases
```

**macOS:**
```bash
brew install pandoc
```

**Linux (Debian/Ubuntu):**
```bash
sudo apt install pandoc
```

### 2. 安装 Python 依赖

```bash
pip install -r requirements.txt
```

或手动安装：
```bash
pip install pypandoc python-docx
```

## 使用方法

### 基本用法

```bash
# 转换当前目录下的所有 MD 文件（原地生成 DOCX）
python md2word.py .

# 转换指定目录
python md2word.py D:\work\docs

# 指定输出目录（所有文件输出到同一目录）
python md2word.py D:\work\aio-doc\help -o ./output

# 保持原有目录结构
python md2word.py D:\work\docs -o ./output --keep-structure
```

### 参数说明

| 参数 | 说明 |
|------|------|
| `directory` | 要扫描的目录路径（必需） |
| `-o, --output` | 输出目录（不指定则原地生成） |
| `-e, --exclude` | 排除的目录，默认: `node_modules .git __pycache__ venv .venv` |
| `-w, --workers` | 并发数，默认: 4 |
| `--keep-structure` | 保持原有目录结构 |

### 示例

```bash
# 排除特定目录
python md2word.py . --exclude node_modules .git dist build

# 设置并发数为 8
python md2word.py ./docs -o ./output -w 8

# 转换并保持目录结构
python md2word.py ./source -o ./word-output --keep-structure
```

## 功能特点

- **递归扫描** - 自动扫描所有子目录中的 Markdown 文件
- **多线程并发** - 支持多线程并行转换，提高效率
- **跳过已存在文件** - 自动跳过已转换的文件，避免重复工作
- **灵活的输出方式** - 支持原地输出、指定目录扁平输出、保持目录结构输出
- **目录排除** - 可排除不需要转换的目录
- **图片支持** - 自动提取并处理 Markdown 中的图片

## 注意事项

1. 转换前请确保已安装 Pandoc
2. 如果文件名相同但在不同子目录，使用扁平输出时会覆盖，建议使用 `--keep-structure`
3. 转换失败会显示错误信息但不会中断整个流程

## 常见问题

**Q: 提示找不到 pandoc**

A: 请确保 Pandoc 已安装并添加到系统 PATH 环境变量中。

**Q: 转换后格式不对**

A: Pandoc 对复杂格式的支持有限，建议检查 Markdown 源文件的格式规范性。

**Q: 中文乱码**

A: 确保源 Markdown 文件使用 UTF-8 编码保存。