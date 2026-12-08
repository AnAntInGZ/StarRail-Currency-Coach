import argparse
import json
from pathlib import Path


def main():
    parser=argparse.ArgumentParser(description='StarRail Currency Coach')
    parser.add_argument('--image',type=Path,help='读取截图，输出完整局面和决策 JSON')
    parser.add_argument('--output',type=Path)
    parser.add_argument('--game-version')
    parser.add_argument('--experimental',action='store_true',help='启用尚未实战验证的策略')
    parser.add_argument('--mode',choices=('win','collect'),default='win')
    parser.add_argument('--demo',action='store_true',help='计算明确标记的离线演示局面')
    parser.add_argument('--sync',action='store_true',help='同步候选策略库')
    parser.add_argument('--download-assets',action='store_true',help='下载识别图像素材')
    args=parser.parse_args()
    from .library import load_library,sync_library
    library=sync_library() if args.sync else load_library()
    if args.download_assets:
        from .vision import download_assets
        print(json.dumps(download_assets(library),ensure_ascii=False));return
    if args.sync and not args.image and not args.demo:
        print(f"已同步版本 {library['version']}，候选阵容 {len(library['routes'])} 条");return
    if args.image or args.demo:
        from .decision import recommend
        if args.demo:
            from .demo import demo_state
            state=demo_state()
        else:
            from PIL import Image
            from .core import Analyzer,normalize
            from .vision import Vision
            analyzer=Analyzer();analyzer.names={normalize(n):n for n in library['roles']}
            analyzer.equipment={normalize(n):n for n in library['equipment']}
            with Image.open(args.image) as image:
                state=Vision(library).enrich(image,analyzer.scan(image))
            state['stable']=True;state['mode']='静态截图'
        state['decision']=recommend(state,library,args.mode,args.game_version,args.experimental)
        content=json.dumps(state,ensure_ascii=False,indent=2)
        if args.output:
            args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(content,encoding='utf-8');print(f'已保存：{args.output.resolve()}')
        else:print(content)
    else:
        from .ui import launch
        launch()


if __name__=='__main__':main()
