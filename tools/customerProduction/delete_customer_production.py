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


class DxeMcpTool_CustomerProduction_Delete(Tool):
    """Tool for deleting customer production."""

    def _invoke(
        self, tool_parameters: dict[str, Any]
    ) -> Generator[ToolInvokeMessage, None, None]:
        app_key = self.runtime.credentials.get("app_key")
        app_secret = self.runtime.credentials.get("app_secret")
        base_url = self.runtime.credentials.get("base_url", "")
        endpoint = "/api/v2/customerProduction/delect"
        url = urljoin(base_url.rstrip("/") + "/", endpoint)

        # 获取必要参数
        id = tool_parameters.get("id")
        if not id:
            yield self.create_text_message("缺少必要参数：id")
            return

        timestamp = str(int(time.time() * 1000))
        sign = get_sign(url, app_key, app_secret, timestamp)

        headers = {
            "Accept": "application/json",
            "timestamp": timestamp,
            "sign": sign,
            "app_key": app_key,
        }

        params = {
            "id": id,
        }

        logger.info(f"[DxeMcpTool_CustomerProduction_Delete] Request URL: {url}")
        logger.info(
            f"[DxeMcpTool_CustomerProduction_Delete] Headers: {json.dumps(headers, ensure_ascii=False)}"
        )

        try:
            start_time = time.time()
            response = requests.get(url, params=params, headers=headers, timeout=5)
            duration = time.time() - start_time
            logger.info(f"[DxeMcpTool_CustomerProduction_Delete] Request completed in {duration:.2f}s")
            response.raise_for_status()

            data = response.json()
            logger.info(f"[DxeMcpTool_CustomerProduction_Delete] Response type: {type(data)}")
            yield self.create_json_message(data)

        except requests.exceptions.RequestException as e:
            logger.error(f"[DxeMcpTool_CustomerProduction_Delete] HTTP request failed: {e}", exc_info=True)
            yield self.create_text_message(f"HTTP request failed: {e}")
        except json.JSONDecodeError:
            logger.error(
                "[DxeMcpTool_CustomerProduction_Delete] Failed to parse JSON response", exc_info=True
            )
            yield self.create_text_message("Failed to parse JSON response")
        except Exception as e:
            logger.error(f"[DxeMcpTool_CustomerProduction_Delete] Unexpected error: {e}", exc_info=True)
            yield self.create_text_message(f"Unexpected error: {e}")