"""使用合成商店图验证真实 OCR 链路，不代表实机准确率。"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from PIL import Image, ImageDraw, ImageFont
from currency_assistant.core import Analyzer, Stability


def main():
    candidates = [Path('/System/Library/Fonts/STHeiti Medium.ttc'), Path('C:/Windows/Fonts/msyh.ttc')]
    font_path = next((p for p in candidates if p.exists()), None)
    if font_path is None:
        raise RuntimeError('未找到中文字体，请在 macOS 或安装微软雅黑的 Windows 运行')
    image = Image.new('RGB', (1920, 1080), '#182334')
    draw = ImageDraw.Draw(image)
    font = ImageFont.truetype(str(font_path), 30)
    names = ['那刻夏', '刻律德菈', '花火', '星期日', '白露']
    for i, name in enumerate(names):
        x = 367 + 269 * i
        draw.rounded_rectangle((x, 70, x + 240, 337), radius=12, fill='#30405a')
        draw.text((x + 10, 290), name, font=font, fill='white')
        draw.text((x + 210, 290), '2', font=font, fill='white')
    for point, text in [((1580, 960), '收起'), ((1570, 470), '刷新'), ((1620, 900), '32'), ((1430, 65), '80'), ((890, 230), '4/5')]:
        draw.text(point, text, font=font, fill='white')
    destination = ROOT / 'artifacts/smoke'
    destination.mkdir(parents=True, exist_ok=True)
    image.save(destination / 'synthetic-shop.png')
    analyzer = Analyzer()
    state = analyzer.scan(image)
    assert state['page'] == '商店', state
    assert [o['name'] for o in state['offers']] == names, state['offers']
    assert [o['price'] for o in state['offers']] == [2] * 5, state['offers']
    assert state['gold'] == 32, state['gold']
    gate = Stability()
    gate.update(state)
    assert not state['stable']
    gate.update(state)
    assert state['stable']
    assert '版本' in analyzer.advise(state, None)[0]
    changed = analyzer.parse([])
    gate.update(changed)
    assert not changed['stable'] and not changed['offers']
    (destination / 'result.json').write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f"通过：真实 OCR 识别 5 张卡、5 个价格、金币；稳定门控和版本门控正常。耗时 {state['elapsed']} 秒。")


if __name__ == '__main__':
    main()
