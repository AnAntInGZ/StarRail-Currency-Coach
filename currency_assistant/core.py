"""识别可见文字；未出现的角色身份和装备不从历史画面推断。"""

import json
import re
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def normalize(text):
    return re.sub(r"\s+", "", text).translate(str.maketrans({"•": "·", "・": "·", "．": "."}))


class Analyzer:
    def __init__(self, data_path=None):
        self.catalog = json.loads((data_path or ROOT / "data/catalog.json").read_text(encoding="utf-8"))
        self.names = {normalize(name): name for name in self.catalog["roles"]}
        self.equipment = {normalize(name): name for name in self.catalog["equipment"]}
        self.engine = None

    def scan(self, image):
        import numpy as np
        from rapidocr import RapidOCR, OCRVersion, ModelType
        if self.engine is None:
            self.engine = RapidOCR(params={
                "Det.ocr_version": OCRVersion.PPOCRV4, "Det.model_type": ModelType.MOBILE,
                "Rec.ocr_version": OCRVersion.PPOCRV5, "Rec.model_type": ModelType.MOBILE,
                "EngineConfig.onnxruntime.intra_op_num_threads": 2,
                "EngineConfig.onnxruntime.inter_op_num_threads": 2,
                "Global.log_level": "warning",
            })
        width, height = image.size
        if abs(width / height - 16 / 9) > 0.02 or width < 1280:
            raise ValueError("请使用至少 1280×720 的 16:9 游戏客户区截图；推荐 1920×1080")
        started = time.monotonic()
        frame = image.convert("RGB").resize((1920, 1080))
        # RapidOCR 的 ndarray 输入按 BGR 处理，避免颜色通道颠倒。
        result = self.engine(np.asarray(frame)[:, :, ::-1].copy())
        tokens = []
        for box, text, confidence in zip(result.boxes if result.boxes is not None else [], result.txts or [], result.scores if result.scores is not None else []):
            tokens.append({"text": text, "confidence": float(confidence),
                           "x": float(sum(p[0] for p in box) / 4), "y": float(sum(p[1] for p in box) / 4),
                           "box": [[float(x), float(y)] for x, y in box]})
        state = self.parse(tokens)
        # 单个报价较小，整屏检测漏框时在固定报价区单独识别，不用角色基础费用补值。
        for offer in state["offers"]:
            if offer["name"] is None or offer["price"] is not None:
                continue
            x = 367 + 269 * (offer["slot"] - 1)
            crop = frame.crop((x + 198, 287, x + 245, 330)).resize((141, 129))
            local = self.engine(np.asarray(crop)[:, :, ::-1].copy(), use_det=False, use_cls=False)
            if not local.txts or local.scores is None:
                continue
            digits = normalize(local.txts[0])
            if local.scores[0] < 0.90 or not re.fullmatch(r"[1-9]\d?", digits) or int(digits) > 30:
                continue
            tokens = [t for t in tokens if not (x + 190 <= t["x"] <= x + 247 and 280 <= t["y"] <= 340)]
            tokens.append({"text": digits, "confidence": float(local.scores[0]), "x": x + 224, "y": 310,
                           "box": [[x+198,287],[x+245,287],[x+245,330],[x+198,330]]})
        state = self.parse(tokens)
        state["elapsed"] = round(time.monotonic() - started, 3)
        state["tokens"] = tokens
        return state

    def parse(self, tokens):
        good = [t for t in tokens if t["confidence"] >= 0.85]

        def inside(area):
            x1, y1, x2, y2 = area
            return sorted([t for t in good if x1 <= t["x"] <= x2 and y1 <= t["y"] <= y2], key=lambda t: t["x"])

        def words(area):
            return "".join(normalize(t["text"]) for t in inside(area))

        def number(area, maximum):
            values = {int(normalize(t["text"])) for t in inside(area) if re.fullmatch(r"\d{1,4}", normalize(t["text"]))}
            return next(iter(values)) if len(values) == 1 and next(iter(values)) <= maximum else None

        shop_open = "收起" in words((1500, 930, 1740, 1040)) and "刷新" in words((1510, 430, 1740, 580))
        board_open = "商店" in words((1500, 930, 1740, 1040)) or "出战" in words((1680, 690, 1919, 820))
        detail_names=[self.names[normalize(t['text'])] for t in inside((1480,199,1806,251)) if normalize(t['text']) in self.names]
        detail_name=detail_names[0] if len(detail_names)==1 and any('出售' in t['text'] for t in inside((1600,850,1919,1000))) else None
        page = '详情' if detail_name else "商店" if shop_open else "棋盘" if board_open else "未确认页面"
        offers = []
        if shop_open:
            for i in range(5):
                x = 367 + 269 * i
                line = words((x, 280, x + 245, 340))
                matches = [key for key in self.names if line.startswith(key)]
                name = max(matches, key=len) if matches else None
                # 名字与价格粘连时只接收纯数字尾缀，不把金币图标猜成价格。
                suffix = line[len(name):] if name else ""
                price = int(suffix) if re.fullmatch(r"\d{1,2}", suffix) else None
                if price is not None and not 1 <= price <= 30:
                    price = None
                offers.append({"slot": i + 1, "name": self.names.get(name), "price": price, "stars": None})
        units = []
        if page in ("棋盘", "商店"):
            for t in good:
                key = normalize(t["text"])
                if key not in self.names or not 375 <= t["x"] <= 1500:
                    continue
                zone = "前台" if 350 <= t["y"] < 540 else "后台" if 550 <= t["y"] < 780 else "备战席" if 800 <= t["y"] < 1000 else None
                if zone:
                    units.append({"name": self.names[key], "zone": zone, "x": round(t["x"]), "y": round(t["y"]), "stars": None})
        equipment = sorted({self.equipment[normalize(t["text"])] for t in good if normalize(t["text"]) in self.equipment})
        capacity_text = words((840, 210, 1060, 295))
        capacity_match = re.fullmatch(r"(\d{1,2})[/／](\d{1,2})", capacity_text)
        capacity = [int(x) for x in capacity_match.groups()] if capacity_match else None
        if capacity and not 0 <= capacity[0] <= capacity[1] <= 20:
            capacity = None
        return {"page": page, "detail_name":detail_name, "offers": offers, "units": units, "equipment_text": equipment,
                "gold": number((1612, 890, 1686, 946), 9999) if page != "未确认页面" else None,
                "hp": number((1422, 62, 1491, 100), 999) if page != "未确认页面" else None,
                "capacity": capacity, "stable": False,
                "unknown": ["仅凭头像无法确认的角色", "图标星级", "装备归属", "账号收集历史"]}

    def advise(self, state, version):
        if version != self.catalog["version"]:
            return ["当前版本未确认或与策略包不匹配，暂停路线建议。"]
        if not state["stable"]:
            return ["等待连续两次识别一致，暂不推荐操作。"]
        if state["page"] == "未确认页面":
            return ["尚未确认商店或棋盘页面，继续观察。"]
        route = self.catalog["route"]
        matching = [o for o in state["offers"] if o["name"] in route["priority"]]
        matching.sort(key=lambda o: route["priority"].index(o["name"]))
        if not matching:
            return ["当前未识别到这条路线的目标卡；不会据此建议刷新或出售。"]
        advice = []
        for offer in matching:
            name = offer["name"]
            price = offer["price"]
            if price is None or state["gold"] is None:
                cost = "价格或金币未确认"
            elif price > state["gold"]:
                cost = "当前金币不足"
            else:
                cost = f"显示价格 {price}，当前金币足够"
            advice.append(f"第 {offer['slot']} 格 {name}：{cost}。属于候选路线；持有数量、星级未确认，暂不下购买结论。")
        return advice


class Stability:
    def __init__(self):
        self.previous = None

    def reset(self):
        self.previous = None

    def update(self, state):
        snapshot={k:state.get(k) for k in ('page','offers','gold','hp','capacity','equipment_text','inventory','board_complete','detail_name','detail_equipment')}
        snapshot['units']=[{k:u.get(k) for k in ('name','zone','index','stars','equipment','equipment_complete')} for u in state['units']]
        signature=json.dumps(snapshot,ensure_ascii=False,sort_keys=True)
        state["stable"] = self.previous == signature
        self.previous = signature
        return state
