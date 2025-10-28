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


class DxeMcpTool_CustomerProduction_Create(Tool):
    """Tool for creating customer production."""

    def _invoke(
        self, tool_parameters: dict[str, Any]
    ) -> Generator[ToolInvokeMessage, None, None]:
        app_key = self.runtime.credentials.get("app_key")
        app_secret = self.runtime.credentials.get("app_secret")
        base_url = self.runtime.credentials.get("base_url", "")
        endpoint = "/api/v2/customerProduction/create"
        url = urljoin(base_url.rstrip("/") + "/", endpoint)

        # 获取必要参数
        productionId = tool_parameters.get("productionId")
        if not productionId:
            yield self.create_text_message("缺少必要参数：productionId")
            return

        # 获取可选参数
        openObjectId = tool_parameters.get("openObjectId")
        warranty_start_date = tool_parameters.get("warranty_start_date")
        warranty_end_date = tool_parameters.get("warranty_end_date")
        purchasing_date = tool_parameters.get("purchasing_date")

        timestamp = str(int(time.time() * 1000))
        sign = get_sign(url, app_key, app_secret, timestamp)

        headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
            "timestamp": timestamp,
            "sign": sign,
            "app_key": app_key,
        }

        # 构造请求体
        payload = {
            "productionId": productionId,
            "openObjectId": openObjectId,
            "warranty_start_date": warranty_start_date,
            "warranty_end_date": warranty_end_date,
            "purchasing_date": purchasing_date
        }

        # 过滤空值参数
        payload = {k: v for k, v in payload.items() if v is not None}

        logger.info(f"[DxeMcpTool_CustomerProduction_Create] Request URL: {url}")
        logger.info(
            f"[DxeMcpTool_CustomerProduction_Create] Headers: {json.dumps(headers, ensure_ascii=False)}"
        )
        logger.info(
            f"[DxeMcpTool_CustomerProduction_Create] Payload: {json.dumps(payload, ensure_ascii=False)}"
        )

        try:
            start_time = time.time()
            response = requests.post(url, json=payload, headers=headers, timeout=5)
            duration = time.time() - start_time
            logger.info(f"[DxeMcpTool_CustomerProduction_Create] Request completed in {duration:.2f}s")
            response.raise_for_status()

            data = response.json()
            logger.info(f"[DxeMcpTool_CustomerProduction_Create] Response type: {type(data)}")
            yield self.create_json_message(data)

        except requests.exceptions.RequestException as e:
            logger.error(f"[DxeMcpTool_CustomerProduction_Create] HTTP request failed: {e}", exc_info=True)
            yield self.create_text_message(f"HTTP request failed: {e}")
        except json.JSONDecodeError:
            logger.error(
                "[DxeMcpTool_CustomerProduction_Create] Failed to parse JSON response", exc_info=True
            )
            yield self.create_text_message("Failed to parse JSON response")
        except Exception as e:
            logger.error(f"[DxeMcpTool_CustomerProduction_Create] Unexpected error: {e}", exc_info=True)
            yield self.create_text_message(f"Unexpected error: {e}")