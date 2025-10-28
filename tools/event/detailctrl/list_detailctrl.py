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

class DxeMcpTool_Event_Detailctrl_List(Tool):
    def _invoke(self, params: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        try:
            # 从runtime.credentials获取认证信息
            app_key = self.runtime.credentials.get("app_key")
            app_secret = self.runtime.credentials.get("app_secret")
            base_url = self.runtime.credentials.get("base_url", '')
            endpoint = "/api/v2/event/detailctrl/list"
            # 构建请求URL
            url = urljoin(base_url, endpoint)
            
            
            # 构建查询参数
            query_params = {
                "eventId": params.get("eventId"),
                "detailCtrlTmplId": params.get("detailCtrlTmplId"),
            }
            
            # 使用工具类获取签名
            timestamp = str(int(time.time() * 1000))
            sign = get_sign(url, app_key, app_secret, timestamp)
            
            # 构建请求头
            headers = {
                'Content-Type': 'application/json',
                'app_key': app_key,
                'timestamp': str(timestamp),
                'sign': sign
            }
            
            logger.info(f"准备请求查询事件明细控件内容列表接口: {url}")
            logger.info(f"请求参数: {query_params}")
            
            # 发送GET请求
            response = requests.get(url, params=query_params, headers=headers, timeout=30)
            
            # 检查响应状态
            response.raise_for_status()
            
            # 解析响应
            result = response.json()
            logger.info(f"查询事件明细控件内容列表接口响应: {result}")
            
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