import os
import socket
from datetime import date

import httpx
from fastapi import FastAPI
from fastapi.responses import PlainTextResponse

WEEKDAYS = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]
F02_API_URL = os.environ["F02_API_URL"]

# 超时必须比上一层调用方的短，上一层才能收到这里的报错，而不是自己先超时
client = httpx.AsyncClient(timeout=3)

app = FastAPI(title="f03 日期计算器")


# 只给 K8s 探针直接访问 Pod 用，不经过 Ingress，所以不放在 /api 下
@app.get("/healthz")
def healthz():
    return {"status": "ok"}


@app.get("/api/info")
def info():
    return {"product": "f03 日期计算器", "env": os.environ.get("APP_ENV", "local"), "pod": socket.gethostname()}


@app.get("/api/between")
def between(start: date, end: date):
    days = (end - start).days
    return {
        "days": days,
        "weeks": round(days / 7, 1),
        "start_weekday": WEEKDAYS[start.weekday()],
        "end_weekday": WEEKDAYS[end.weekday()],
    }


@app.get("/api/complex_call", response_class=PlainTextResponse)
async def complex_call():
    try:
        r = await client.get(f"{F02_API_URL}/api/complex_call")
    except httpx.HTTPError as e:
        return PlainTextResponse(f"f03 调用 f02 失败: {type(e).__name__} {e}", status_code=502)
    if r.status_code != 200:
        return PlainTextResponse(f"f03 调用 f02 失败: HTTP {r.status_code} {r.text}", status_code=502)
    return f"i-am-f03-call-[{r.text}]"
