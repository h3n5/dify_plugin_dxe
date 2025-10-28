from typing import Any
from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError
import requests
from utils.index import get_sign

import logging
from dify_plugin.config.logger_format import plugin_logger_handler

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logger.addHandler(plugin_logger_handler)


class DxeMcpProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        base_url = credentials.get("base_url", "")
        app_key = credentials.get("app_key")
        app_secret = credentials.get("app_secret")

        logger.info(f"Validating credentials: base_url={base_url}, app_key={app_key}")

        if not app_key or not app_secret:
            raise ToolProviderCredentialValidationError("Missing app_key or app_secret")

        endpoint = "/api/getsign"
        url = base_url + endpoint

        headers = {"Accept": "application/json"}
        payload = {
            "appKey": app_key,
            "appSecret": app_secret,
            "url": url,
        }

        logger.info(f"Validation request URL: {url}")
        logger.info(f"Payload: {payload}")

        try:
            response = requests.post(url, json=payload, headers=headers, timeout=5)
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            logger.error(f"Credential check HTTP request failed: {e}", exc_info=True)
            raise ToolProviderCredentialValidationError(
                f"Credential check HTTP error: {e}"
            )

        try:
            data = response.json()
        except ValueError:
            logger.error("Credential check response is not valid JSON", exc_info=True)
            raise ToolProviderCredentialValidationError(
                "Credential check response is not valid JSON"
            )

        logger.info(f"Credential check response: {data}")

        timestamp = data.get("data", {}).get("timestamp")
        remote_token = data.get("data", {}).get("sign")

        if not timestamp or not remote_token:
            raise ToolProviderCredentialValidationError(
                "Missing timestamp or sign in response"
            )

        # Compute local sign and compare
        local_token = get_sign(url, app_key, app_secret, timestamp)
        logger.info(f"Local sign: {local_token}")
        logger.info(f"Remote sign: {remote_token}")

        if local_token != remote_token:
            raise ToolProviderCredentialValidationError(
                "Sign check failed: local and remote mismatch"
            )

        logger.info("Credential validation succeeded.")
        return None
