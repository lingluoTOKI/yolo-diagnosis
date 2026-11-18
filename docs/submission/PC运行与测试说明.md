# PC运行与测试说明

## 安装前提

核心桌面功能需要Windows、Python环境和显示设备。开发板、麦克风、摄像头不影响本地图像分类主流程。历史桌面环境为Python 3.9、PyTorch 2.5.1、TorchVision 0.20.1、NumPy 1.26.4和PyQt5；训练使用独立环境。新安装示例选Python 3.10，不将其描述为已完成从零验证。

完整解压后，在项目根目录执行：

```powershell
py -3.10 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe visualization_test2.py
```

`requirements.txt` 引用PC依赖，后者引用核心依赖；核心依赖安装项目内修改过的Ultralytics。不要只安装网上同名框架替代本地源码。GPU加速需要驱动及匹配的PyTorch CUDA版本；无匹配GPU时使用CPU。可选语音安装 `requirements-voice.txt`，Vosk离线模型需另行取得并配置。开发板依赖不属于默认安装。

## 启动与配置

安装后双击 `启动系统.cmd`，或继续使用上述Python启动命令。EXE仅包装启动过程，不能取代依赖安装。启动日志生成于 `runtime/startup_logs/`。Windows SmartScreen提示与未使用公共代码签名证书有关，本包不修改系统防护设置。

默认读取 `configs/app_config.example.json`；保存系统设置后产生 `app_config.json`。网络配置同理从 `system_config.example.json` 初始化。可使用 `EYE_MODEL_PATH`、`EYE_FRAMEWORK_PATH`、`EYE_DEVICE`、`EYE_HISTORY_DB` 覆盖相应设置。路径相对于解压目录；默认权重随包提供。

配置模板保留历史 `image_size=224` 字段，但当前权重自带分类预处理实际采用512，服务器也按512执行。不要据该字段把部署模型写成224输入，也不要无验证地重新导出224的ONNX。

## 功能操作

加载图像后开始分类，查看八类概率；分类成功后可生成辅助建议并进入多轮问答。批量页逐项显示处理与保存状态，历史页支持筛选、详情和导出。阅读字号独立于界面字号。摄像头需权限和可用设备；拍照载入后按静态图像分类。

本地分类和历史查询无账号要求；DeepSeek问答需有效密钥，语音合成需网络。失败时应显示明确提示，不将本地参考文本误标为在线回答。语音停止、重复朗读与缓存需结合实际设备验证。

## 自动化检查

在已安装依赖的环境运行：

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest tests/test_gui_classification.py tests/test_application_services.py tests/test_course_submission.py -q
.\.venv\Scripts\python.exe scripts/check_pc_runtime.py --device cpu
```

需要单图模型检查时，在最后一条命令加入 `--image` 和获准使用的图像路径。检查脚本不保存分类历史。上述三组测试是核心自动化入口；`tests/voice`、`tests/network`和历史脚本可能需要真实设备或额外服务，不应不加区分地运行全部测试。

## 常见问题

| 现象 | 排查方法 |
| --- | --- |
| 缺少Python模块 | 确认安装与启动使用同一个虚拟环境，再依据对应依赖文件安装 |
| 模型加载失败 | 检查权重文件、框架源码目录与启动日志，避免混用另一套Ultralytics |
| CUDA不可用 | 先切换CPU验证主流程，再处理驱动和PyTorch版本 |
| 摄像头一直打开中 | 关闭占用设备的程序，检查权限并重新打开；仍失败应记录型号和日志 |
| 首次朗读等待 | 检查外部语音服务网络；缓存只能减少重复文本的生成时间 |
| 在线回答不可用 | 检查密钥与网络，区分本地参考和在线回复 |

完整新环境安装及硬件验收状态见同目录验收记录，不由依赖清单存在推定已通过。
