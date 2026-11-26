#!/usr/bin/env python3
# coding: utf-8
"""Local browser/API entry point for the deterministic report renderer."""
import io
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from html import escape
from urllib.parse import parse_qs

from analyze import load_stream, make_report

MAX_BODY = 2_000_000

FORM = '''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>电商经营诊断</title><style>body{font:16px/1.5 system-ui;max-width:820px;margin:40px auto;padding:0 20px;color:#182b3a}label{display:block;margin:18px 0 6px;font-weight:700}input,textarea,select{font:inherit;width:100%;padding:10px;border:1px solid #aebdc8;border-radius:7px}textarea{min-height:260px}button{background:#123f63;color:white;border:0;padding:12px 20px;border-radius:7px;font:inherit;margin-top:20px}.note{background:#fff5d7;padding:15px;border-radius:8px}</style><h1>电商经营诊断</h1><p class="note">本地演示入口。数据仅在当前进程内处理；关闭服务后不保存提交内容。真实经营数据需先核对字段口径与数据使用权限。</p><form method="post" action="/analyze"><label>报告标题</label><input name="title" value="电商经营诊断"><label>证据状态</label><select name="status"><option value="simulated">模拟案例</option><option value="observed">用户提供数据</option></select><label>来源说明</label><input name="source_note" required placeholder="文件来源、数据日期、覆盖范围和限制"><label>CSV 内容</label><textarea name="csv" required placeholder="粘贴符合 references/data-contract.md 的 CSV"></textarea><button type="submit">生成 HTML 报告</button></form></html>'''


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            self.respond(200, FORM)
        else:
            self.respond(404, "Not found")

    def do_POST(self):
        if self.path not in ("/analyze", "/api/analyze"):
            self.respond(404, "Not found")
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if size <= 0 or size > MAX_BODY:
                raise ValueError("Request must contain 1–2,000,000 bytes")
            body = self.rfile.read(size)
            if self.path == "/api/analyze":
                payload = json.loads(body.decode("utf-8"))
                if not isinstance(payload, dict):
                    raise ValueError("JSON body must be an object")
                data = {"csv": payload["csv"], "title": payload["title"], "status": payload["evidence_status"], "source_note": payload["source_note"]}
            else:
                params = parse_qs(body.decode("utf-8"), keep_blank_values=True)
                data = {key: params.get(key, [""])[0] for key in ("csv", "title", "status", "source_note")}
            if any(not isinstance(value, str) for value in data.values()):
                raise ValueError("All input fields must be text")
            if data["status"] not in ("simulated", "observed") or not data["source_note"].strip() or not data["title"].strip():
                raise ValueError("Title, source note, and valid evidence status are required")
            rows = load_stream(io.StringIO(data["csv"]))
            self.respond(200, make_report(rows, data["title"], data["status"], data["source_note"]))
        except (ValueError, KeyError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            self.respond(400, f"<!doctype html><meta charset='utf-8'><h1>输入错误</h1><p>{escape(str(exc))}</p>")

    def respond(self, status, content):
        raw = content.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(raw)


if __name__ == "__main__":
    print("Open http://127.0.0.1:8765")
    HTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
