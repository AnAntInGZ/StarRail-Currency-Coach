# 来源

本项目代码以 GPL-3.0 发布，见 LICENSE。

- OCR：[RapidAI/RapidOCR](https://github.com/RapidAI/RapidOCR)，当前使用 rapidocr 3.10.1，PP-OCRv4 检测及 PP-OCRv5 mobile 识别。
- 推理：ONNX Runtime；图像处理：Pillow、NumPy；桌面 UI：Qt for Python；截图：MSS。各依赖及模型保留其各自许可证。
- 界面坐标与实现研究：[March7thAssistant](https://github.com/moesnow/March7thAssistant)，参考提交 4f54dd23624a45b7a735d27a7e5842f9765761a8。未引入其自动操作任务循环。
- 数据接口研究：[hsr_currency_war_transfer](https://github.com/NullOkami47/hsr_currency_war_transfer)，参考提交 c3db75a6aa73f8e2feb162a62e438ccd3f82c373。
- 游戏名称和目录数据来自国服货币战争网页配置；候选攻略来源及作者保存在 data/catalog.json 中。代码许可证不改变第三方内容与资产权利归属。

`data/markers/new.png` 来自上述 March7thAssistant 提交的 `assets/images/screen/currency_wars/new.png`，用于明确可见的新图鉴标记匹配。星标和后台边缘规则亦依据该项目实现改写，保留 GPL-3.0。
