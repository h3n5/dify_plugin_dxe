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



class DxeMcpTool_Order_Update_MatchField(Tool):
    """Tool for creating an order."""

    def _invoke(
        self, tool_parameters: dict[str, Any]
    ) -> Generator[ToolInvokeMessage, None, None]:
        app_key = self.runtime.credentials.get("app_key")
        app_secret = self.runtime.credentials.get("app_secret")
        base_url = self.runtime.credentials.get("base_url", "")
        endpoint = "/api/v2/order/update/matchField"
        url = urljoin(base_url.rstrip("/") + "/", endpoint)

        id = tool_parameters.get("id")
        tmplId = tool_parameters.get("tmplId")

        fields_raw = tool_parameters.get("fields", "[]")
        try:
            data = json.loads(fields_raw)
            result = {item["name"]: item["value"] for item in data}
        except (json.JSONDecodeError, KeyError, TypeError) as e:
            logger.error(
                f"[DxeMcpTool_Order_Update_MatchField] Invalid fields format: {fields_raw}",
                exc_info=True,
            )
            yield self.create_text_message(f"Invalid fields format: {e}")
            return

        timestamp = str(int(time.time() * 1000))
        sign = get_sign(url, app_key, app_secret, timestamp)

        headers = {
            "Accept": "application/json",
            "timestamp": timestamp,
            "sign": sign,
            "app_key": app_key,
        }

        payload = {"id": id} | {"tmplId": tmplId} | result

        logger.info(f"[DxeMcpTool_Order_Update_MatchField] Invoked with id={id}")
        logger.info(
            f"[DxeMcpTool_Order_Update_MatchField] Payload: {json.dumps(payload, ensure_ascii=False)}"
        )
        logger.info(f"[DxeMcpTool_Order_Update_MatchField] Request URL: {url}")
        logger.info(
            f"[DxeMcpTool_Order_Update_MatchField] Headers: {json.dumps(headers, ensure_ascii=False)}"
        )

        try:
            start_time = time.time()
            response = requests.post(url, json=payload, headers=headers, timeout=5)
            duration = time.time() - start_time
            logger.info(f"[DxeMcpTool_Order_Update_MatchField] Request completed in {duration:.2f}s")
            response.raise_for_status()

            data = response.json()
            logger.info(f"[DxeMcpTool_Order_Update_MatchField] Response type: {type(data)}")
            yield self.create_json_message(data)

        except requests.exceptions.RequestException as e:
            logger.error(f"[DxeMcpTool_Order_Update_MatchField] HTTP request failed: {e}", exc_info=True)
            yield self.create_text_message(f"HTTP request failed: {e}")
        except json.JSONDecodeError:
            logger.error(
                "[DxeMcpTool_Order_Update_MatchField] Failed to parse JSON response", exc_info=True
            )
            yield self.create_text_message("Failed to parse JSON response")
        except Exception as e:
            logger.error(f"[DxeMcpTool_Order_Update_MatchField] Unexpected error: {e}", exc_info=True)
            yield self.create_text_message(f"Unexpected error: {e}")
