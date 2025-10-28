from collections.abc import Generator
import json
import time
from typing import Any
from urllib.parse import urljoin
import requests
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from utils.index import get_sign

import logging
from dify_plugin.config.logger_format import plugin_logger_handler

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logger.addHandler(plugin_logger_handler)


class DxeMcpTool_Product_Query_Create(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        """执行工具主逻辑"""
        try:
            # 从runtime.credentials获取认证信息
            app_key = self.runtime.credentials.get("app_key")
            app_secret = self.runtime.credentials.get("app_secret")
            base_url = self.runtime.credentials.get("base_url", '')
            endpoint = "/api/v2/production/create"
            url = urljoin(base_url.rstrip("/") + "/", endpoint)
            
            # 准备业务参数
            business_params = tool_parameters.copy()
            business_params = {}
            for key, value in tool_parameters.items():
                if value is not None:
                    business_params[key] = value
            
            # 生成签名所需的时间戳和body
            timestamp = str(int(time.time() * 1000))
            sign = get_sign(url, app_key, app_secret, timestamp)
            
            # 构建请求头
            headers = {
                'Content-Type': 'application/json',
                'app_key': app_key,
                'timestamp': timestamp,
                'sign': sign
            }
            
            
            # 发送请求
            
            response = requests.post(url, headers=headers, json=business_params, timeout=30.0)
            
            response.raise_for_status()
            result = response.json()
            logger.info(f"请求成功，响应状态码: {response.status_code}")
            
            # 返回结果
            yield self.create_json_message(result)
            
        except requests.exceptions.RequestException as e:
            logger.error(f"[DxeMcpTool_Order_Get] HTTP request failed: {e}", exc_info=True)
            yield self.create_text_message(f"HTTP request failed: {e}")
        except json.JSONDecodeError:
            logger.error(
                "[DxeMcpTool_Order_Get] Failed to parse JSON response", exc_info=True
            )
            yield self.create_text_message("Failed to parse JSON response")
        except Exception as e:
            logger.error(f"[DxeMcpTool_Order_Get] Unexpected error: {e}", exc_info=True)
            yield self.create_text_message(f"Unexpected error: {e}")