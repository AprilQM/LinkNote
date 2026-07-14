import json
import time
import os
import re
from typing import Callable, Any, List

from fastapi import Request, Response
from fastapi.routing import APIRoute


class LoggedRoute(APIRoute):
    def get_route_handler(self) -> Callable:
        original_route_handler = super().get_route_handler()

        async def custom_route_handler(request: Request) -> Response:
            # ---- 记录请求信息 ----
            log_data = {
                "timestamp": time.time(),
                "method": request.method,
                "url": str(request.url),
                "path_params": dict(request.path_params),
                "query_params": dict(request.query_params),
                "headers": dict(request.headers),
                "body": None,
                "response": None,
                "status_code": None,
                "duration_ms": None,
            }

            # 仅对 JSON 请求体尝试读取（避免 multipart/form-data 等出错）
            if (
                    request.method in ("POST", "PUT", "PATCH")
                    and "application/json" in request.headers.get("content-type", "")
            ):
                try:
                    body = await request.json()
                    log_data["body"] = body
                except Exception as e:
                    log_data["body"] = f"[无法写入JSON文件: {str(e)}]"
            else:
                # GET 请求等，body 为空
                log_data["body"] = None

            # ---- 执行原始路由处理 ----
            start_time = time.perf_counter()
            response = await original_route_handler(request)
            duration = (time.perf_counter() - start_time) * 1000  # 毫秒

            # ---- 记录响应信息 ----
            log_data["duration_ms"] = round(duration, 2)

            # 尝试读取响应体（注意：有些响应如 StreamingResponse 不能读）
            resp_body = b""
            try:
                if hasattr(response, "body"):
                    resp_body = response.body
                elif hasattr(response, "streaming") and response.streaming:
                    # 对于流式响应，不记录 body（或只记录部分）
                    resp_body = b"[Streaming response]"
                else:
                    resp_body = await response.body if callable(response.body) else response.body
            except Exception:
                resp_body = b"[Unable to read response body]"

            # 解码响应体为字符串（如果是 JSON）
            try:
                if isinstance(resp_body, bytes):
                    resp_text = resp_body.decode("utf-8")
                    # 尝试解析为 JSON（如果不是，保留原字符串）
                    log_data["response"] = json.loads(resp_text)
                else:
                    log_data["response"] = str(resp_body)
            except (UnicodeDecodeError, json.JSONDecodeError):
                log_data["response"] = "[Non-JSON or binary response]"

            log_data["status_code"] = response.status_code

            # ---- 写入 JSON 日志文件 ----
            self._write_log_to_file(log_data)

            return response

        return custom_route_handler

    def _write_log_to_file(self, log_data: dict):
        """将日志写入 JSONL 文件（每行一个 JSON 对象）"""
        t = time.localtime()
        log_filename = f"{str(t.tm_year).zfill(4)}-{str(t.tm_mon).zfill(2)}-{str(t.tm_mday).zfill(2)}.jsonl"
        log_path = os.getenv("LOG_PATH", "./logs/") + log_filename
        try:
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(log_data, ensure_ascii=False) + "\n")
        except Exception as e:
            # 避免日志写入失败影响主流程
            print(f"Failed to write log: {e}")


def read_log(date: str) -> List[dict]:
    if not re.match(r"\d{4}-\d{2}-\d{2}", date):
        raise ValueError("Invalid date format")

    log_path = os.getenv("LOG_PATH", "./logs/") + date + ".jsonl"
    if not os.path.exists(log_path):
        raise FileNotFoundError("Log file not found")

    log_list = open(log_path).read().split("\n")
    log_list = [json.loads(log) for log in log_list if log]

    return log_list


def get_log_length(date: str) -> int:
    if not re.match(r"\d{4}-\d{2}-\d{2}", date):
        raise ValueError("Invalid date format")

    log_path = os.getenv("LOG_PATH", "./logs/") + date + ".jsonl"
    if not os.path.exists(log_path):
        raise FileNotFoundError("Log file not found")

    with open(log_path, "r") as f:
        return sum(1 for _ in f)
