# 提交包目录与代码职责

本目录清单对应课程提交包，不以开发机器的缓存、完整数据集或个人配置作为运行前提。

| 路径 | 职责 |
| --- | --- |
| `visualization_test2.py` | Windows桌面主入口和界面编排 |
| `src/core/classification.py` | 权重加载、八类输出验证与分类服务 |
| `src/core/history.py` | SQLite记录、查询和导出数据组织 |
| `src/core/llm.py` | 在线语言调用、超时和有限历史上下文 |
| `src/core/reference_advice.py` | 明确标识来源的本地参考文本 |
| `src/visualization/` | 界面组件及保留的历史实现；以主入口实际导入为准 |
| `src/server/app.py` | 网页API、访问门、上传、问答、语音和历史接口 |
| `src/server/onnx_classifier.py` | CPU推理、预处理与输出校验 |
| `src/server/static/` | 网页界面和浏览器资源 |
| `src/pc/`、`src/network/`、`src/board/` | 可选开发板通信、采集及交互实现 |
| `configs/` | 配置读取和示例配置；运行后才生成个人配置 |
| `assets/` | 软件图标与视觉素材 |
| `models/custom/AKConv_best_moudle/best.pt` | 当前桌面默认权重，历史目录名不代表含AKConv |
| `models/server/best512.onnx` | 当前服务器512输入权重 |
| `models/custom/`其他文件 | 历史备用或导出权重，不参与默认入口时不能混作当前模型 |
| `ultralytics-main/` | 修改过的框架源码、配置、许可证与构建说明 |
| `scripts/` | 启动、环境检查、实验审计、模型导出等辅助工具 |
| `tests/` | 自动化及历史手工测试；核心验收命令见PC运行说明 |
| `ablation*.ipynb` | 历史训练编排代码，复现前需要配置原始环境路径 |
| `deploy/` | 服务与反向代理模板；示例中域名和路径须适配部署机器 |
| `docs/guide/` | 正式提交使用的运行、来源、验收和复现说明 |
| `docs/evidence/` | 有日期的历史记录与本次只读在线复查证据 |
| `课程设计报告/` | 四份课程报告DOCX |

启动时生成的 `runtime/`、个人配置、历史数据库及音频缓存不是提交源码的一部分。运行说明使用相对于解压根目录的路径；训练Notebook中的绝对路径保留为历史代码条件，具体迁移步骤见实验复现说明。
