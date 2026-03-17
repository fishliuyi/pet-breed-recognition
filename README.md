# 🐕 宠物品种识别系统

基于LLM视觉模型, 识别技术的宠物品种智能识别系统，支持猫、狗等多种宠物的品种、年龄、性别等特征分析。

## ✨ 功能特性

- 🎯 **精准识别**：支持 100+ 种常见宠物品种识别
- 📸 **多源输入**：支持本地图片文件和远程 URL
- 🤖 **AI 驱动**：基于主流LLM多模态大模型, 本项目采用本地模型测试，qwen2.5vl:7b
- 📊 **详细分析**：提供品种、年龄、性别、体型等多维度分析
- 🔧 **灵活配置**：支持环境变量和提示词自定义
- 📝 **结构化输出**：JSON 格式结果，易于集成

## 🚀 快速开始

### 1. 环境要求

- Python 3.11+
- Ollama 本地服务（或其他兼容 OpenAI API 的服务）
- Conda（推荐）或 pip

### 2. 安装依赖

#### 方式一：使用 Conda（推荐）

```bash
# 创建并激活 conda 环境
conda env create -f environment.yml
conda activate pet3
```

#### 方式二：使用 pip

```bash
# 安装依赖
pip install -r requirements.txt
```

### 3. 模型配置

编辑 `.env.development` 文件，修改模型配置信息：

```bash
# Ollama 本地服务配置
MODEL_URL=http://localhost:11434/v1
MODEL_NAME=qwen2.5vl:7b
API_KEY=ollama
```

**参数说明：**
- `MODEL_URL`: 大模型服务地址
- `MODEL_NAME`: 使用的模型名称
- `API_KEY`: API 密钥（Ollama 默认为 ollama）

**支持的服务：**
- **Ollama**（推荐）：本地部署，免费使用
- **其他 OpenAI 兼容服务**：如 DeepSeek、Moonshot、GLM 等

### 4. 启动 Ollama 服务

```bash
# 安装 Ollama（Windows）
# 访问 https://ollama.ai 下载安装包

# 拉取模型
ollama pull qwen2.5vl:7b

# 启动服务（默认端口 11434）
ollama serve
```

### 5. 运行程序

#### 默认环境（开发环境）

```bash
# 识别本地图片
python main.py --url "path/to/your/pet.jpg"

# 识别网络图片
python main.py --url "https://example.com/pet.jpg"
```

#### 多环境支持

项目支持通过 `APP_ENV` 环境变量切换不同的配置：

```bash
# Windows PowerShell
$env:APP_ENV="development"; python main.py --url "pet.jpg"

# Windows CMD
set APP_ENV=development && python main.py --url "pet.jpg"

# Linux/Mac
export APP_ENV=development && python main.py --url "pet.jpg"
```

**环境配置说明：**

| 环境 | APP_ENV 值 | 配置文件 | 用途 |
|------|-----------|----------|------|
| 开发环境 | development | .env.development | 本地测试，使用 Ollama 本地服务 |
| 生产环境 | production | .env.production | 线上部署，可使用商业 API |
| 测试环境 | testing | .env.testing | 单元测试和集成测试 |

**示例：切换到生产环境**

1. 创建 `.env.production` 文件：
```bash
MODEL_URL=https://api.deepseek.com/v1
MODEL_NAME=deepseek-chat
API_KEY=sk-your-production-api-key
```

2. 运行程序：
```bash
# PowerShell
$env:APP_ENV="production"; python main.py --url "pet.jpg"
```

## 📋 使用说明

### 命令行参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `--url` | string | 是 | 图片路径或 URL |

### 输出示例

```
======================================================================
🐕 宠物犬种识别结果：
======================================================================
类型：狗
品种：金毛寻回犬
颜色：金黄色
年龄：青年
性别：公
体型：大型
毛发：长毛
置信度：95.50%
描述：这是一只成年雄性金毛寻回犬，拥有浓密的金黄色长毛，体型匀称健壮，眼神温和友善，展现出典型的温顺性格特征。
======================================================================
```

## 🛠️ 高级配置

### 自定义提示词

编辑 `prompts/pet.txt` 文件可以自定义识别维度和输出格式。

### 日志管理

系统会自动在 `logs/` 目录下生成日志文件，支持：
- 按大小轮转（默认 50MB）
- 保留最近 5 个备份
- 控制台和文件双输出

### 模型参数调优

在 `pet_breed_recognize.py` 中可调整以下参数：

```python
DEFAULT_MODEL_PARAMS = {
    "temperature": 0,      # 降低随机性，提高确定性
    "timeout": 60,         # 请求超时时间（秒）
    "max_retries": 2,      # 最大重试次数
}
```

## 📁 项目结构

```
pet3/
├── main.py                 # 主程序入口
├── pet_breed_recognize.py  # 核心识别服务
├── log.py                  # 日志模块
├── prompts/                # 提示词目录
│   └── pet.txt            # 宠物识别提示词
├── logs/                   # 日志输出目录（自动生成）
├── .env.development        # 开发环境配置
├── environment.yml         # Conda 环境配置
└── README.md              # 项目文档
```

## 🔍 核心技术

- **LangChain**: LLM 应用开发框架
- **Pydantic**: 数据验证和序列化
- **视觉语言模型**: Qwen2.5VL-7B（本地部署）
- **结构化输出**: JSON 格式，便于集成

## ⚠️ 注意事项

1. **首次运行**：确保 Ollama 服务已启动且模型已下载
2. **图片格式**：支持常见图片格式（JPG, PNG, WEBP 等）
3. **网络要求**：使用本地模型无需联网，远程 URL 需要网络访问
4. **识别精度**：复杂光线、角度、遮挡可能影响识别准确率

## 🤝 常见问题

### Q: 如何切换其他模型？
A: 修改 `.env.development` 中的 `MODEL_NAME`，如 `qwen2.5vl:72b`

### Q: 支持哪些宠物类型？
A: 主要支持猫、狗等常见宠物，理论上可识别任何动物

### Q: 如何提高识别准确率？
A: 
- 使用清晰、光线充足的图片
- 确保宠物主体完整可见
- 避免过度遮挡和模糊

## 📄 许可证

MIT License

## 🙏 致谢

- 感谢 Qwen 团队提供的优秀视觉模型
- 感谢 LangChain 社区的开源贡献