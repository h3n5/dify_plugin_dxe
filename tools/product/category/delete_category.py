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


class DxeMcpTool_Product_Category_Delete(Tool):
    """删除产品类别工具"""

    def _invoke(
        self, tool_parameters: dict[str, Any]
    ) -> Generator[ToolInvokeMessage, None, None]:
        app_key = self.runtime.credentials.get("app_key")
        app_secret = self.runtime.credentials.get("app_secret")
        base_url = self.runtime.credentials.get("base_url", "")
        endpoint = "/api/v2/productionCategory/delete"
        url = urljoin(base_url.rstrip("/") + "/", endpoint)

        # 验证必要的业务参数
        id = tool_parameters.get("id")
        if not id:
            yield self.create_text_message("缺少必要的参数：id")
            return

        # 准备查询参数
        query_params = tool_parameters.copy()

        # 生成时间戳
        timestamp = str(int(time.time() * 1000))
        
        # 使用utils.index.get_sign生成签名
        sign = get_sign(url, app_key, app_secret, timestamp)

        headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
            "timestamp": timestamp,
            "sign": sign,
            "app_key": app_key,
        }

        logger.info(f"[DxeMcpTool_Product_Category_Delete] Request URL: {url}")
        logger.info(
            f"[DxeMcpTool_Product_Category_Delete] Headers: {json.dumps(headers, ensure_ascii=False)}"
        )
        logger.info(
            f"[DxeMcpTool_Product_Category_Delete] Query Parameters: {json.dumps(query_params, ensure_ascii=False)}"
        )

        try:
            start_time = time.time()
            response = requests.get(url, params=query_params, headers=headers, timeout=30)
            duration = time.time() - start_time
            logger.info(f"[DxeMcpTool_Product_Category_Delete] Request completed in {duration:.2f}s")
            response.raise_for_status()

            data = response.json()
            logger.info(f"[DxeMcpTool_Product_Category_Delete] Response type: {type(data)}")
            yield self.create_json_message(data)

        except requests.exceptions.RequestException as e:
            logger.error(f"[DxeMcpTool_Product_Category_Delete] HTTP request failed: {e}", exc_info=True)
            yield self.create_text_message(f"HTTP request failed: {e}")
        except json.JSONDecodeError:
            logger.error(
                "[DxeMcpTool_Product_Category_Delete] Failed to parse JSON response", exc_info=True
            )
            yield self.create_text_message("Failed to parse JSON response")
        except Exception as e:
            logger.error(f"[DxeMcpTool_Product_Category_Delete] Unexpected error: {e}", exc_info=True)
            yield self.create_text_message(f"Unexpected error: {e}")