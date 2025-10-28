from collections.abc import Generator
import json
import time
from typing import Any
import requests
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from utils.index import get_sign
from urllib.parse import urljoin

import logging
from dify_plugin.config.logger_format import plugin_logger_handler

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logger.addHandler(plugin_logger_handler)


class DxeMcpTool(Tool):
    def _invoke(
        self, tool_parameters: dict[str, Any]
    ) -> Generator[ToolInvokeMessage, None, None]:
        app_key = self.runtime.credentials.get("app_key")
        app_secret = self.runtime.credentials.get("app_secret")
        base_url = self.runtime.credentials.get("base_url", "")
        endpoint = "/api/v2/sms/sendSms"
        url = urljoin(base_url.rstrip('/') + '/', endpoint)

        timestamp = str(int(time.time() * 1000))
        sign = get_sign(url, app_key, app_secret, timestamp)

        headers = {
            "Accept": "application/json",
            "timestamp": timestamp,
            "sign": sign,
            "app_key": app_key,
        }
        logger.info(f"Credentials: app_key={app_key}, base_url={base_url}, app_secret={app_secret}")
        logger.info(f"Request URL: {url}")
        logger.info(f"Headers: {json.dumps(headers, ensure_ascii=False)}")

        orderId = tool_parameters.get("orderId")
        code = tool_parameters.get("code")
        phone = tool_parameters.get("phone")
        content = tool_parameters.get("content")
        signature = tool_parameters.get("signature")
        payload = {"orderId": orderId, "code": code, "phone": phone, "content": content, "signature": signature}

        logger.info(f"[DxeMcpTool_Send_Sms] Payload: {json.dumps(payload, ensure_ascii=False)}")

        try:
            start_time = time.time()
            response = requests.post(url, headers=headers, timeout=5, json=payload)
            duration = time.time() - start_time
            logger.info(f"[DxeMcpTool_Send_SMS] Request completed in {duration:.2f}s")
            response.raise_for_status()
            data = response.json()
            logger.info(
                f"Response received successfully, keys: {list(data.keys()) if isinstance(data, dict) else type(data)}"
            )
            yield self.create_json_message(data)

        except requests.exceptions.RequestException as e:
            logger.error(f"HTTP request failed: {e}", exc_info=True)
            yield self.create_text_message(f"HTTP request failed: {e}")

        except json.JSONDecodeError:
            logger.error("Failed to parse JSON response", exc_info=True)
            yield self.create_text_message("Failed to parse JSON response")

        except Exception as e:
            logger.error(f"Unexpected error occurred: {e}", exc_info=True)
            yield self.create_text_message(f"Unexpected error: {e}")
