import os
import json
import re
import base64
import requests
from pathlib import Path
from typing import Optional, Dict, Any
from functools import lru_cache

from log import Log
from pydantic import BaseModel, Field
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.output_parsers import PydanticOutputParser
from langchain_openai import ChatOpenAI


# 输出模型定义
class PetRecognitionResult(BaseModel):
    """宠物识别结果模型"""
    type: str = Field(description="宠物类型", min_length=1)
    breed: str = Field(description="品种", min_length=1)
    color: str = Field(description="颜色", min_length=1)
    age: str = Field(description="年龄", min_length=1)
    gender: str = Field(description="性别", min_length=1)
    size: str = Field(description="体型", min_length=1)
    fur: str = Field(description="毛发", min_length=1)
    description: str = Field(description="描述", min_length=1)
    confidence: float = Field(description="置信度", ge=0.0, le=1.0)


class PetBreedRecognize:
    """宠物品种识别服务"""

    # 默认模型参数
    DEFAULT_MODEL_PARAMS: Dict[str, Any] = {
        "temperature": 0,
        "timeout": 60,
        "max_retries": 2,
    }

    # 系统提示词
    SYSTEM_PROMPT: str = "你是一个专业的宠物医生，擅长通过外观判断宠物特征和精神状态。"

    log = Log(__qualname__)

    def __init__(self, prompt_path: str = "./prompts/pet.txt", model_params: Optional[Dict[str, Any]] = None):
        """
        初始化宠物品种识别服务

        Args:
            prompt_path: 提示词文件路径
            model_params: 模型参数配置，覆盖默认值
        """
        # 加载环境变量
        model_url = os.getenv("MODEL_URL")
        self.model_name = os.getenv("MODEL_NAME")
        api_key = os.getenv("API_KEY")

        # 验证必要的环境变量
        self._validate_env_vars(model_url, self.model_name, api_key)

        # 合并模型参数
        self.model_params = {
            **self.DEFAULT_MODEL_PARAMS, **(model_params or {})}

        # 加载提示词
        self.prompt = self._load_prompt(prompt_path)

        # 初始化 ChatOpenAI 客户端
        self.client = ChatOpenAI(
            api_key=api_key,
            base_url=model_url,
            model=self.model_name,
            **self.model_params
        )

        # 初始化输出解析器
        self.parser = PydanticOutputParser(
            pydantic_object=PetRecognitionResult)

        self.log.info(f"✓ 宠物识别服务初始化完成，模型：{self.model_name}")

    @staticmethod
    def _validate_env_vars(model_url: Optional[str], model_name: Optional[str], api_key: Optional[str]) -> None:
        """
        验证环境变量是否完整

        Raises:
            ValueError: 当必要的环境变量缺失时
        """
        missing_vars = []
        if not model_url:
            missing_vars.append("MODEL_URL")
        if not model_name:
            missing_vars.append("MODEL_NAME")
        if not api_key:
            missing_vars.append("API_KEY")

        if missing_vars:
            raise ValueError(f"缺少必要的环境变量：{', '.join(missing_vars)}")

    def _load_prompt(self, prompt_path: str) -> str:
        """
        从文件加载提示词

        Args:
            prompt_path: 提示词文件路径

        Returns:
            str: 提示词内容

        Raises:
            FileNotFoundError: 当提示词文件不存在时
        """
        prompt_file_path = Path(prompt_path)

        # 如果是相对路径，在多个位置尝试查找
        if not prompt_file_path.is_absolute():
            search_paths = [
                Path.cwd() / prompt_path,  # 当前工作目录
                Path(__file__).parent / prompt_path,  # 脚本所在目录
                Path(__file__).parent.parent / prompt_path,  # 项目根目录
            ]

            for path in search_paths:
                if path.exists():
                    prompt_file_path = path
                    break

        if not prompt_file_path.exists():
            raise FileNotFoundError(f"提示词文件不存在：{prompt_file_path}")

        try:
            with open(prompt_file_path, 'r', encoding='utf-8') as f:
                prompt_content = f.read().strip()

            self.log.info(f"✓ 已加载提示词文件：{prompt_file_path}")
            return prompt_content
        except UnicodeDecodeError as e:
            raise ValueError(f"提示词文件编码错误：{e}")

    @lru_cache(maxsize=128)
    def _get_image(self, image_url: str) -> str:
        """
        获取图片的 base64 编码（带缓存）

        Args:
            image_url: 图片 URL 或本地路径

        Returns:
            str: base64 编码的图片数据

        Raises:
            FileNotFoundError: 当本地图片不存在时
            Exception: 当图片处理异常时
        """
        try:
            if image_url.startswith(('http://', 'https://')):
                response = requests.get(image_url, timeout=30)
                response.raise_for_status()
                image_data = response.content
            else:
                image_path = Path(image_url).resolve()
                if not image_path.exists():
                    raise FileNotFoundError(f"本地图片不存在：{image_path}")
                with open(image_path, 'rb') as f:
                    image_data = f.read()

            image_base64 = base64.b64encode(image_data).decode('utf-8')
            return f"data:image/jpeg;base64,{image_base64}"
        except FileNotFoundError:
            raise
        except requests.exceptions.Timeout:
            raise Exception("图片下载超时")
        except requests.exceptions.RequestException as e:
            raise Exception(f"网络请求失败：{e}")
        except Exception as e:
            raise Exception(f"图片处理异常：{e}")

    def _extract_json(self, result_text: str) -> PetRecognitionResult:
        """
        从响应中提取 JSON 部分，去除思考过程等无关内容

        Args:
            result_text: API 返回的原始文本

        Returns:
            PetRecognitionResult: 解析后的结果对象

        Raises:
            Exception: 当 JSON 解析失败时
        """
        # 首先尝试直接使用解析器
        try:
            return self.parser.parse(result_text)
        except Exception as parse_error:
            self.log.warning(f"⚠️ 首次解析失败，尝试清理后重新解析：{parse_error}")

            # 尝试提取 markdown 代码块中的 JSON
            json_pattern = r'```(?:json)?\s*([\s\S]*?)```'
            matches = re.findall(json_pattern, result_text)

            if matches:
                json_text = matches[-1].strip()
            else:
                # 手动提取 JSON 对象
                start = result_text.find('{')
                end = result_text.rfind('}') + 1
                json_text = result_text[start:end] if start != - \
                    1 and end > start else result_text

            # 二次尝试解析
            try:
                data = json.loads(json_text)
                result = PetRecognitionResult(**data)
                self.log.info("✓ JSON 清理后解析成功")
                return result
            except json.JSONDecodeError as e:
                raise Exception(f"JSON 格式错误：{e}\n原始内容：{json_text[:500]}")
            except Exception as e:
                raise Exception(f"数据验证失败：{e}\n原始内容：{json_text[:500]}")

    @log.performance_monitor("宠物识别")
    def recognize(self, image_url: str) -> PetRecognitionResult:
        """
        识别宠物图片

        Args:
            image_url: 图片 URL 或本地路径

        Returns:
            PetRecognitionResult: 识别结果

        Raises:
            Exception: 当识别过程出现异常时
        """
        self.log.info(f"🔍 开始识别图片：{image_url[:50]}...")

        # 获取图片 base64 编码
        image_source = self._get_image(image_url)

        try:
            # 构建消息
            system_message = SystemMessage(content=self.SYSTEM_PROMPT)
            human_message = HumanMessage(
                content=[
                    {"type": "text", "text": self.prompt},
                    {"type": "image_url", "image_url": {"url": image_source}}
                ]
            )
            messages = [system_message, human_message]

            # 调用 API
            self.log.info(f"正在调用 {self.model_name} API...")
            response = self.client.invoke(messages)

            # 验证响应
            if not response or not hasattr(response, 'content'):
                raise Exception("API 返回空响应，可能是网络问题或 API Key 无效")

            result_text = response.content

            if not result_text:
                raise Exception("API 返回空内容")

            # 解析结果
            result = self._extract_json(result_text)

            self.log.info(f"✓ 识别成功，置信度：{result.confidence * 100:.2f}%")
            return result

        except Exception as e:
            self.log.error(f"❌ 识别失败：{e}")
            raise
