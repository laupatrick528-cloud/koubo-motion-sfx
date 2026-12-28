#!/usr/bin/env python3
"""调用 Overlay Studio 本地导出接口，把 overlay JSON 导出为透明动效层。

用法:
  python3 export_overlay.py --overlay demo-overlay.json --duration 10.5 \
      --out-dir ./exports [--base http://localhost:5177] [--fps 30]

前置: Overlay Studio 的 dev server 已在 --base 地址运行
     (cd motion-playground && npm run dev)。
说明: /api/export 的响应会等到导出结束才返回，所以这里把 POST 放到
     后台线程，主线程轮询 /api/export-status 显示进度。
"""
import argparse
import json
import sys
import threading
import time
import urllib.request
import urllib.error


def post_export(base, job, result):
    req = urllib.request.Request(
        base + "/api/export",
        data=json.dumps(job).encode(),
        headers={"Content-Type": "application/json", "Origin": base},
    )
    try:
        with urllib.request.urlopen(req, timeout=3600) as r:
            result["body"] = r.read().decode()
    except urllib.error.HTTPError as e:
        result["body"] = f"HTTP {e.code}: " + e.read().decode()
    except Exception as e:  # 连接被服务端在完成时关闭等情况，靠 status 判定
        result["body"] = f"({type(e).__name__})"


def get_status(base):
    with urllib.request.urlopen(base + "/api/export-status", timeout=10) as r:
        return json.loads(r.read().decode())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--overlay", required=True, help="overlay JSON 文件路径")
    ap.add_argument("--duration", required=True, type=float, help="导出时长(秒)")
    ap.add_argument("--out-dir", required=True, help="输出文件夹(必须已存在)")
    ap.add_argument("--base", default="http://localhost:5177")
    ap.add_argument("--fps", type=int, default=30)
    a = ap.parse_args()

    doc = json.load(open(a.overlay, encoding="utf-8"))
    job = {"duration": a.duration, "mode": "timeline", "doc": doc,
           "fps": a.fps, "outputDir": a.out_dir}
    result = {}
    t = threading.Thread(target=post_export, args=(a.base, job, result), daemon=True)
    t.start()

    last = ""
    while True:
        time.sleep(5)
        try:
            s = get_status(a.base)
        except Exception:
            continue
        line = f"stage={s.get('stage')} frame={s.get('frame')}/{s.get('total')}"
        if line != last:
            print(line, flush=True)
            last = line
        if not s.get("running"):
            if s.get("ok"):
                res = s.get("result") or {}
                print("OK mov:", res.get("mov"))
                if res.get("webm"):
                    print("OK webm:", res.get("webm"))
                return 0
            print("导出失败:", json.dumps(s, ensure_ascii=False)[:500], file=sys.stderr)
            if result.get("body"):
                print(result["body"][:500], file=sys.stderr)
            return 1


if __name__ == "__main__":
    sys.exit(main())
