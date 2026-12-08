# StarRail Currency Coach · 货币战争助手

**简体中文** | [English](README.en.md)

《崩坏：星穹铁道》货币战争的本地桌面助手。通过 OCR 和图像匹配观察游戏，在主客户端和悬浮窗中提供阵容、购买、上场、装备与摆位建议。所有游戏操作由玩家完成。

> 当前是 Alpha：客户端与决策流程已实现，Windows 实机识别准确率及策略胜率尚未验证。自带三条实验路线，需要在设置中明确启用。不会把未知状态当成已知事实，也不会声称算出了全局最优解。

![客户端离线演示](docs/assets/client.png)

## 客户端

- **实时局面**：商店、金币、生命、人口、场上与备战席、推荐前后台名单。
- **决策**：比较分阶段阵容、单笔购买及互斥备选、补齐上场与换位、条件出售、装备和合成建议。
- **两种目标**：胜率模式按路线匹配排序；收集模式优先明确标注“未解锁／新图鉴”的可买卡。未显示标记的历史收集状态为未知。
- **阵容库**：前期、中期、成型角色及目标星级，保留作者和原攻略链接。
- **对局记录**：内存中保存最近 200 个稳定局面，玩家主动导出 JSON。
- **数据更新**：后台同步候选阵容、角色和装备目录，版本与实验策略重新确认后启用。
- **识别与悬浮窗**：本地 OCR、多尺度头像／装备匹配、星标分量识别、稳定性检查、短时棋盘快照。切出或状态过期时撤回建议。

## Windows 使用

1. 安装 **Python 3.11 64 位**，包含 Python Launcher。
2. 下载或克隆源码，双击 `start.bat`。首次安装依赖；首次识别下载模型，以后本地推理。
3. 游戏使用国服简体中文、窗口模式、**1920×1080 客户区**。屏幕分辨率和游戏客户区尺寸不是同一项。
4. 打开设置，点击“下载角色与装备识别素材”。确认当前游戏版本；若使用自带策略，显式开启“允许实验策略”。
5. 点击“开始陪玩”，切回游戏。需要时开启“游戏悬浮窗”。

无需游戏即可点击 **离线演示**，体验主客户端、棋盘建议和两种模式。演示有明显标识，不会被当作实时数据。

实时采集要求 Windows 10 2004 或更高版本。当前不支持国际服、其他语言、云游戏或任意窗口尺寸。macOS 可运行客户端、截图分析和离线演示，但不支持实时游戏采集。

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m currency_assistant
```

## 决策如何产生

系统先按人口选择前期、中期或成型阶段，按已持有角色、星级和商店目标比较路线。持有阵容完整时，用动态规划选择当前持有角色组合，约束前台最多 4 人、后台最多 6 人，优先阶段目标、星级与较少移动。分数是可解释的启发式分数，**不是胜率**。

购买必须满足角色、现价、金币、持有星级和备战席空位已确认。同次只给一笔主购买，其他购买作为互斥备选。出售仅针对满备战席中一星、装备确认为空、且不在当前路线任何阶段目标内的角色。装备与合成也要求归属、空位及材料可确认。

未知信息只暂停依赖它的操作；不会默认一星、无装备或已解锁。羁绊人数可显示，但不根据缺失的档位数据猜测触发效果。

## 数据与隐私

- 自带数据标记为 **4.7 / S2**，采集日期为 2026-12-08，含三条公开攻略。请以实际客户端版本为准。
- 局内决策不调用大模型或远程 OCR。首次模型／图像素材下载及主动同步策略需要网络。
- 识别结果默认仅在内存；点击导出后才写入选定文件。
- 候选策略和素材缓存在 Windows `%LOCALAPPDATA%\StarRailCurrencyCoach`；其他系统位于 `~/.local/share/StarRailCurrencyCoach`。
- 更新策略库不等于完成实战验证，更新后不会自动将新路线标成“已验证”。

## 命令行

```powershell
# 截图分析（截图应只包含游戏客户区）
.venv\Scripts\python.exe -m currency_assistant --image shop.png --game-version 4.7 --experimental --output result.json
# 无需游戏的决策演示
.venv\Scripts\python.exe -m currency_assistant --demo --mode collect --game-version 4.7 --experimental
# 主动同步数据或下载识别素材
.venv\Scripts\python.exe -m currency_assistant --sync
.venv\Scripts\python.exe -m currency_assistant --download-assets
```

## 开发与验证

```powershell
.venv\Scripts\python.exe tools/check_client.py
.venv\Scripts\python.exe tools/smoke_ocr.py
```

已在 macOS 验证：真实 OCR 合成图识别、金币／空位／版本约束、两种目标的购买选择、合法前后台组合、GUI 显示与状态撤回。合成图、离线局面和离屏 UI 检查不能代替 Windows 实机测试。

双击 `build_windows.bat` 可用 PyInstaller 构建 Windows 客户端。仓库的 Windows Actions 也会检查并打包，构建成功后可从该次运行的 Artifacts 下载。仅有构建脚本不代表构建已经成功，请查看具体运行结果。

## 当前限制

- 头像资源与游戏卡面裁切并不总一致，当前会拒绝低置信度身份。特殊角色、遮挡、发光和动态布局可能导致状态不完整。
- 星级、装备槽与图鉴标记的识别规则尚需更多真实画面验证。装备归属未完整确认时，装备操作暂停；不会输出看似完整的猜测。
- 商店遮住棋盘时最多引用 5 秒内、金币未变的已确认棋盘快照，之后暂停依赖持有阵容的建议。
- 数据评分不模拟实际战斗，尚不支持所有阵容与特殊机制。缺少经验价格／商店概率时不会建议盲目刷新或升级。
- 端到端 1～2 秒更新是目标，不是当前所有机器上的保证。
- 英文 README 不代表已支持英文游戏界面；客户端当前显示简体中文。

详见 [实现与验收](docs/client.md)、[数据接口调研](docs/feasibility.md)。

## 技术与来源

[RapidOCR](https://github.com/RapidAI/RapidOCR) 3.10.1、PP-OCRv4 检测、PP-OCRv5 mobile 识别、ONNX Runtime CPU、OpenCV、PySide6、MSS。

参考 [March7thAssistant](https://github.com/moesnow/March7thAssistant) 的货币战争布局与识别思路，以及 [hsr_currency_war_transfer](https://github.com/NullOkami47/hsr_currency_war_transfer) 的只读接口实现。代码采用 [GPL-3.0](LICENSE)，第三方组件和数据来源见 [THIRD_PARTY.md](THIRD_PARTY.md)。
