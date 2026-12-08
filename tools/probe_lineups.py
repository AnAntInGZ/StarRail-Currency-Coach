"""只读探测货币战争配置和攻略接口，不需要账号或 Cookie。"""

import argparse
import json
import sys
import time
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timezone
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--region", choices=("cn", "global"), default="cn")
    parser.add_argument("--detail-id", help="可选的公开攻略 ID")
    parser.add_argument("--output", type=Path, default=Path("artifacts/api-probe"))
    args = parser.parse_args()
    if args.detail_id and (len(args.detail_id) != 24 or any(c not in "0123456789abcdefABCDEF" for c in args.detail_id)):
        parser.error("攻略 ID 必须是 24 位十六进制字符串")

    host, origin, language = {
        "cn": ("act-api-takumi.miyoushe.com", "https://act.miyoushe.com", "zh-cn"),
        "global": ("sg-act-public-api.hoyolab.com", "https://act.hoyolab.com", "en-us"),
    }[args.region]
    base = f"https://{host}/event/rpgcurrencywar"
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "Origin": origin,
        "Referer": origin + "/",
        "x-rpc-currencywar-tourn": "tourn",
        "x-rpc-device_id": str(uuid.uuid4()),
        "x-rpc-lang": language,
        "x-rpc-platform": "pc",
    }
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    destination = args.output / (args.region + "-" + stamp)
    destination.mkdir(parents=True, exist_ok=False)
    results = []

    def request(name, path, body=None):
        started = time.monotonic()
        record = {"name": name, "url": base + path, "ok": False}
        try:
            data = None if body is None else json.dumps(body).encode()
            req = urllib.request.Request(base + path, data=data, headers=headers)
            with urllib.request.urlopen(req, timeout=20) as response:
                record["http_status"] = response.status
                payload = json.load(response)
            # HTTP 200 不能代表业务成功；失败响应也保留用于复查。
            (destination / f"{name}.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            record["retcode"] = payload.get("retcode")
            record["message"] = payload.get("message")
            record["ok"] = payload.get("retcode") == 0 and isinstance(payload.get("data"), dict)
            if record["ok"]:
                record["data_keys"] = list(payload["data"])
            return payload.get("data") if record["ok"] else None
        except Exception as error:
            record["error"] = f"{type(error).__name__}: {error}"
            return None
        finally:
            record["seconds"] = round(time.monotonic() - started, 3)
            results.append(record)
            print(json.dumps(record, ensure_ascii=False), flush=True)

    request("config", "/game/config?game=hkrpg")
    request("lineups", "/game/lineup/index", {
        "game": "hkrpg", "page": "1", "limit": "3", "lineup_type": "Tourn",
        "role_ids": [], "trait_ids": [], "match_change_job": False,
        "match_hard": False, "order": "Hot",
    })
    if args.detail_id:
        request("detail", "/game/lineup/detail?" + urllib.parse.urlencode({"game": "hkrpg", "id": args.detail_id}))
    (destination / "summary.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"结果目录：{destination.resolve()}")
    return 0 if all(item["ok"] for item in results) else 1


if __name__ == "__main__":
    sys.exit(main())
