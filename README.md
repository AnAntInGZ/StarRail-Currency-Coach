# StarRail Currency Coach · 货币战争助手

**简体中文** | [English](README.en.md)

《崩坏：星穹铁道》货币战争桌面助手。读取游戏画面，在客户端和悬浮窗中提供选牌、上场、装备与摆位建议。

![客户端演示](docs/assets/client.png)

## 功能

- **实时局面**：查看商店、金币、生命、人口、场上角色和备战席。
- **阵容建议**：按前期、中期、成型阶段比较路线，推荐购买、换人、站位和装备。
- **两种模式**：胜率优先按阵容匹配排序，收集优先选取带有新图鉴标记的卡牌。
- **阵容库**：展示角色、目标星级和装备，附作者与攻略链接，支持在线同步。
- **对局记录**：保留最近 200 个稳定局面，可导出 JSON。
- **本地识别**：RapidOCR 与图像匹配，支持实时采集、截图分析和离线演示。

## 开始使用

运行环境：Windows 10 2004 及以上，国服简体中文游戏，窗口模式，**1920×1080 游戏客户区**。

1. 打开 [最新版本下载](https://github.com/AnAntInGZ/StarRail-Currency-Coach/releases/latest)，下载 `Windows-x64-Setup.exe` 安装包。
2. 双击安装并启动客户端，无需安装 Python。免安装使用可下载 `Portable.zip`，解压后运行程序。
3. 在设置中点击“下载角色与装备识别素材”。
4. 点击“开始陪玩”，切回游戏。需要随局查看时，开启“游戏悬浮窗”。

也可以点击 **离线演示**，直接体验客户端。macOS 支持截图分析与离线演示。

从源码启动（需要 Python 3.11）：

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m currency_assistant
```

## 阵容与决策

自带 **4.7 / S2** 的三条攻略路线。设置中的“同步阵容与版本数据”用于更新阵容库，更新后直接生效。

系统根据人口选择阶段，结合持有角色、星级和商店报价排序。动态规划选择上场组合，前台最多 4 人、后台最多 6 人，并考虑目标角色和换位次数。每次给出一笔主购买及备选方案；装备建议结合物品栏、角色装备槽与合成材料生成。

识别在本地运行。首次下载模型、图像素材和同步阵容库需要联网。对局记录保存在内存，点击导出后写入文件；素材与阵容缓存在 `%LOCALAPPDATA%\StarRailCurrencyCoach`，其他系统为 `~/.local/share/StarRailCurrencyCoach`。

## 命令行

```powershell
# 分析游戏客户区截图
.venv\Scripts\python.exe -m currency_assistant --image shop.png --output result.json
# 收集模式演示
.venv\Scripts\python.exe -m currency_assistant --demo --mode collect
# 更新阵容库与识别素材
.venv\Scripts\python.exe -m currency_assistant --sync
.venv\Scripts\python.exe -m currency_assistant --download-assets
```

可用 `--game-version 4.7` 指定游戏版本并检查是否与阵容库一致。

## 开发与打包

```powershell
.venv\Scripts\python.exe tools/check_client.py
.venv\Scripts\python.exe tools/smoke_ocr.py
```

双击 `build_windows.bat` 构建 Windows 客户端。推送 `v主版本.次版本.修订号` 标签（如 `v0.1.1`）后，GitHub Actions 自动检查、打包并发布 GitHub Release，包含安装版、免安装版及 SHA256 校验文件。

当前重点完善头像、装备与图鉴标记识别，以及 Windows 实机验证。决策采用路线匹配评分，暂未实现战斗模拟、刷新和升级规划；羁绊展示人数。详细实现和测试记录见 [开发说明](docs/client.md)。

## 技术与来源

[RapidOCR](https://github.com/RapidAI/RapidOCR) 3.10.1、PP-OCRv4 检测、PP-OCRv5 mobile 识别、ONNX Runtime CPU、OpenCV、PySide6、MSS。

参考 [March7thAssistant](https://github.com/moesnow/March7thAssistant) 的货币战争布局与识别思路，以及 [hsr_currency_war_transfer](https://github.com/NullOkami47/hsr_currency_war_transfer) 的只读接口实现。代码采用 [GPL-3.0](LICENSE)，第三方组件和数据来源见 [THIRD_PARTY.md](THIRD_PARTY.md)。
