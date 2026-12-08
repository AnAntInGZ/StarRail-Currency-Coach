"""从打包程序入口检查决策、资源读取与 OCR 动态依赖。"""
import json
import subprocess
import sys
from pathlib import Path

executable = Path(sys.argv[1]).resolve()
output = Path('artifacts/package').resolve()
output.mkdir(parents=True, exist_ok=True)

for name, args in (
    ('demo', ['--demo', '--mode', 'collect']),
    ('ocr', ['--image', str(Path('artifacts/smoke/synthetic-shop.png').resolve())]),
):
    report = output / f'{name}.json'
    report.unlink(missing_ok=True)
    subprocess.run([str(executable), *args, '--output', str(report)], check=True, timeout=120)
    state = json.loads(report.read_text(encoding='utf-8'))
    if name == 'demo':
        assert len(state['decision']['lineup']) == 5
        assert next(a for a in state['decision']['actions'] if a['kind'] == 'buy')['slot'] == 2
    else:
        assert [o['name'] for o in state['offers']] == ['那刻夏', '刻律德菈', '花火', '星期日', '白露']
        assert [o['price'] for o in state['offers']] == [2] * 5
        assert state['gold'] == 32
print('通过：打包程序决策、数据文件与 OCR 识别')
