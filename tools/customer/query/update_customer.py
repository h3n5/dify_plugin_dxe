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


class DxeMcpTool_Customer_Update(Tool):
    """Tool for updating a customer."""

    def _invoke(
        self, tool_parameters: dict[str, Any]
    ) -> Generator[ToolInvokeMessage, None, None]:
        app_key = self.runtime.credentials.get("app_key")
        app_secret = self.runtime.credentials.get("app_secret")
        base_url = self.runtime.credentials.get("base_url", "")
        endpoint = "/api/v2/customer/update"
        url = urljoin(base_url.rstrip("/") + "/", endpoint)

        # 从JSON字符串参数中解析请求体数据
        json_params = tool_parameters.get("json_params")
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

        timestamp = str(int(time.time() * 1000))
        sign = get_sign(url, app_key, app_secret, timestamp)

        headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
            "timestamp": timestamp,
            "sign": sign,
            "app_key": app_key,
        }

        logger.info(f"[DxeMcpTool_Customer_Update] Request URL: {url}")
        logger.info(
            f"[DxeMcpTool_Customer_Update] Headers: {json.dumps(headers, ensure_ascii=False)}"
        )
        logger.info(
            f"[DxeMcpTool_Customer_Update] Payload: {json.dumps(payload, ensure_ascii=False)}"
        )

        try:
            start_time = time.time()
            response = requests.post(url, json=payload, headers=headers, timeout=5)
            duration = time.time() - start_time
            logger.info(f"[DxeMcpTool_Customer_Update] Request completed in {duration:.2f}s")
            response.raise_for_status()

            data = response.json()
            logger.info(f"[DxeMcpTool_Customer_Update] Response type: {type(data)}")
            yield self.create_json_message(data)

        except requests.exceptions.RequestException as e:
            logger.error(f"[DxeMcpTool_Customer_Update] HTTP request failed: {e}", exc_info=True)
            yield self.create_text_message(f"HTTP request failed: {e}")
        except json.JSONDecodeError:
            logger.error(
                "[DxeMcpTool_Customer_Update] Failed to parse JSON response", exc_info=True
            )
            yield self.create_text_message("Failed to parse JSON response")
        except Exception as e:
            logger.error(f"[DxeMcpTool_Customer_Update] Unexpected error: {e}", exc_info=True)
            yield self.create_text_message(f"Unexpected error: {e}")