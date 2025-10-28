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



class DxeMcpTool_Old_Sparepart_Personal_Listbypage(Tool):
    """Tool for deleting an order."""

    def _invoke(
        self, tool_parameters: dict[str, Any]
    ) -> Generator[ToolInvokeMessage, None, None]:
        app_key = self.runtime.credentials.get("app_key")
        app_secret = self.runtime.credentials.get("app_secret")
        base_url = self.runtime.credentials.get("base_url", "")
        endpoint = "/api/v2/recycle/stock/personal/listbypage"
        url = urljoin(base_url.rstrip("/") + "/", endpoint)

        userId = tool_parameters.get("userId");
        pageIndex = tool_parameters.get("pageIndex");
        pageSize = tool_parameters.get("pageSize");
        keyword = tool_parameters.get("keyword");


        timestamp = str(int(time.time() * 1000))
        sign = get_sign(url, app_key, app_secret, timestamp)

        headers = {
            "Accept": "application/json",
            "timestamp": timestamp,
            "sign": sign,
            "app_key": app_key,
        }

        params = {
            "userId": userId,
            "pageIndex": pageIndex,
            "pageSize": pageSize,
            "keyword": keyword
        }

        logger.info(f"[DxeMcpTool_Old_Sparepart_Personal_Listbypage] Request URL: {url}")
        logger.info(
            f"[DxeMcpTool_Old_Sparepart_Personal_Listbypage] Headers: {json.dumps(headers, ensure_ascii=False)}"
        )

        try:
            start_time = time.time()
            response = requests.get(url, params=params, headers=headers, timeout=5)
            duration = time.time() - start_time
            logger.info(f"[DxeMcpTool_Old_Sparepart_Personal_Listbypage] Request completed in {duration:.2f}s")
            response.raise_for_status()

            data = response.json()
            logger.info(f"[DxeMcpTool_Old_Sparepart_Personal_Listbypage] Response type: {type(data)}")
            yield self.create_json_message(data)

        except requests.exceptions.RequestException as e:
            logger.error(f"[DxeMcpTool_Old_Sparepart_Personal_Listbypage] HTTP request failed: {e}", exc_info=True)
            yield self.create_text_message(f"HTTP request failed: {e}")
        except json.JSONDecodeError:
            logger.error(
                "[DxeMcpTool_Old_Sparepart_Personal_Listbypage] Failed to parse JSON response", exc_info=True
            )
            yield self.create_text_message("Failed to parse JSON response")
        except Exception as e:
            logger.error(f"[DxeMcpTool_Old_Sparepart_Personal_Listbypage] Unexpected error: {e}", exc_info=True)
            yield self.create_text_message(f"Unexpected error: {e}")
