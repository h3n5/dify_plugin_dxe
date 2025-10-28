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

class DxeMcpTool_Event_Create(Tool):
    def _invoke(self, params: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        try:
            # 从runtime.credentials获取认证信息
            app_key = self.runtime.credentials.get("app_key")
            app_secret = self.runtime.credentials.get("app_secret")
            base_url = self.runtime.credentials.get("base_url", '')
            endpoint = "/api/v2/event/create"
            # 构建请求URL
            url = urljoin(base_url, endpoint)
            
            
            # 从JSON字符串参数中解析请求体数据
            json_params = params.get("json_params")
            if not json_params:
                yield self.create_text_message("Error: Missing required parameter: json_params")
                return

            try:
                # 解析JSON字符串
                data = json.loads(json_params)
                payload = {item["name"]: item["value"] for item in data}
                if not isinstance(payload, dict):
                    yield self.create_text_message("Error: json_params must be a valid JSON object")
                    return
            except json.JSONDecodeError:
                yield self.create_text_message("Error: Invalid JSON format in json_params")
                return


            # 使用工具类获取签名（创建一个副本以避免修改原始参数）
            timestamp = str(int(time.time() * 1000))
            sign = get_sign(url, app_key, app_secret, timestamp)
            
            # 构建请求头
            headers = {
                'Content-Type': 'application/json',
                'app_key': app_key,
                'timestamp': str(timestamp),
                'sign': sign
            }
            
            logger.info(f"准备请求新增事件接口: {url}")
            logger.info(f"请求参数: {params}")
            
            # 发送POST请求
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            
            # 检查响应状态
            response.raise_for_status()
            
            # 解析响应
            result = response.json()
            logger.info(f"新增事件接口响应: {result}")
            
            # 返回结果
            yield self.create_json_message(result)
            
        except requests.exceptions.RequestException as e:
            logger.error(f"[DxeMcpTool_Event_Detailctrl_Create] HTTP request failed: {e}", exc_info=True)
            yield self.create_text_message(f"HTTP request failed: {e}")
        except json.JSONDecodeError:
            logger.error(
                "[DxeMcpTool_Event_Detailctrl_Create] Failed to parse JSON response", exc_info=True
            )
            yield self.create_text_message("Failed to parse JSON response")
        except Exception as e:
            logger.error(f"[DxeMcpTool_Event_Detailctrl_Create] Unexpected error: {e}", exc_info=True)
            yield self.create_text_message(f"Unexpected error: {e}")