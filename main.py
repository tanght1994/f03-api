import os
import socket
from datetime import date

from fastapi import FastAPI

WEEKDAYS = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]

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
