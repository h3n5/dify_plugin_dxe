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

class DxeMcpTool_Event_Get(Tool):
    def _invoke(self, params: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        try:
            # 从runtime.credentials获取认证信息
            app_key = self.runtime.credentials.get("app_key")
            app_secret = self.runtime.credentials.get("app_secret")
            base_url = self.runtime.credentials.get("base_url", '')
            
            endpoint = "/api/v2/event/get"
            # 构建请求URL
            url = urljoin(base_url, endpoint)
            
            # 获取业务参数
            id = params.get("id")
            open_object_id = params.get("open_object_id")
            
        
            
            # 准备查询参数
            query_params = {}
            if id is not None:
                query_params["id"] = id
            if open_object_id is not None:
                query_params["open_object_id"] = open_object_id
            
            # 准备签名参数
            sign_params = query_params.copy()
            if "filters" in params:
                sign_params["filters"] = params["filters"]
            
            # 使用工具类获取签名
            timestamp = str(int(time.time() * 1000))
            sign = get_sign(url, app_key, app_secret, timestamp)
            
            # 构建请求头
            headers = {
                "Content-Type": "application/json",
                "app_key": app_key,
                "timestamp": str(timestamp),
                "sign": sign
            }
            
            # 添加filters参数到请求头（如果有）
            filters = params.get("filters")
            if filters:
                headers["filters"] = json.dumps(filters)
            
            logger.info(f"准备请求获取事件信息接口: {url}")
            logger.info(f"请求参数: {query_params}")
            
            # 发送GET请求
            response = requests.get(url, params=query_params, headers=headers, timeout=30)
            
            # 检查响应状态
            response.raise_for_status()
            
            # 解析响应
            result = response.json()
            logger.info(f"获取事件信息接口响应: {result}")
            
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