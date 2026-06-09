# 企业微信截图 OCR 审核 Agent

本项目用于构建一个面向企业微信 PC 端截图的 OCR 审核服务。服务接收结构化业务数据和一批截图，根据上传者指定的任务类型，对截图中的群名、10 位群号编码、发信者企微昵称、客户名、报价信息、消息时间、小程序/视频证据、单聊证据、购买意向跟进证据进行识别和审核。

项目目标不是只做 OCR，而是实现：

```text
OCR 识别 + 企业微信 PC 截图布局解析 + 结构化数据比对 + 任务规则判断 + 置信度分流人工审核
```

## 当前业务背景

API 会传入结构化数据，包括：

- `group_name`：群名，群名末尾包含 10 位数字编码。
- `submitter_id`：提交信息，即发信人 ID，在截图中表现为员工企微昵称。
- `task_name` / `task_type`：任务名称，即四类截图用途之一。
- `customer_name`：客户名，即客户 ID，在截图中可能是完整备注名的一部分。
- `submit_time`：任务提交时间，格式为 `年/月/日 时:分:秒`。
- `images`：上传的一张或多张企业微信 PC 端截图。

业务时间要求：后续检测到的聊天时间必须在 `submit_time` 的前一天之内，否则判断为不合规。第一版如果截图中只有 `HH:MM` 而没有日期，采用方案 B：不使用 `submit_time` 日期补全，时间判断为 `unknown`，进入人工审核或由上层规则处理。

## 四类任务

### 1. 是否发了小程序和视频给客户

任务类型建议命名：`mini_program_and_video`

基础规则：

- 需要证明小程序和视频都已发送。
- 客观上通常需要两张截图组成证据链。
- 两张图必须属于同一个群，并且都必须和 API 群号一致。
- 两张图都必须满足提交时间前 24 小时内。
- 小程序可通过 OCR 文字出现“小程序”或固定卡片样式判断。
- 视频可通过固定视频卡片样式或视频下方小视频图标判断。
- 不需要判断是谁发送。

### 2. 是否发了报价信息给客户

任务类型建议命名：`quote_message`

基础规则：

- 报价当前只检查聊天气泡中的文本。
- 文件、小程序、图片中的报价暂不算。
- 第一版可先判断发信者右侧气泡中是否出现数字相关信息。
- 需要预留可配置关键词位置，关键词由业务后续协商补充。
- 可预留关键词包括 `元`、`价格`、`报价`、`票价`、`总价`、`单价`、`优惠` 等。
- 不需要提取结构化报价金额。
- 不需要和外部报价金额比对。

### 3. 是否后续和客户进行了单聊

任务类型建议命名：`single_chat`

基础规则：

- 截图为企业微信 PC 端单聊窗口。
- 第三类单聊任务不检查群号。
- 顶部必须显示客户名称，否则不算有效。
- 如果顶部客户名称和 API `customer_name` 不一致，则检查截图右下方是否存在客户名片。
- 截图中必须同时存在客户消息气泡和销售消息气泡。
- 客户消息通常在左侧，销售消息通常在右侧。
- 最新消息时间需要在任务提交时间前一天之内。
- 如果业务要求校验 `submitter_id`，但截图中销售昵称不显示，进入人工审核。

### 4. 是否跟进了客户的购买意向

任务类型建议命名：`purchase_intent_followup`

基础规则：

- 判断销售是否主动跟进客户购买意向。
- 销售主动询问也算。
- 不需要输出意向等级。
- 不需要返回原文证据，但内部建议保留命中文本用于调试和人工审核。
- 第一版可使用关键词规则，后续接入语义模型。

## 已确认规则

1. 第三类单聊任务不检查群号。
2. 第一类小程序和视频的两张截图必须属于同一个群，并且都必须和 API 群号一致。
3. 第一类小程序和视频的两张截图都必须满足提交时间前 24 小时内。
4. 报价任务需要预留可配置关键词位置，关键词由业务后续协商补充。
5. 群聊中右侧销售气泡上方不显示销售企微昵称时，进入人工审核。
6. 单聊任务如果需要校验 `submitter_id`，但截图中销售昵称不显示，进入人工审核。
7. 只有 `HH:MM` 的时间采用方案 B：不使用 `submit_time` 日期补全，时间判断为 `unknown`，进入人工审核或由上层规则处理。
8. 需要保存原图、OCR 原始结果、判断结果和人工审核结果，用于后续优化与审核反馈闭环。

## 推荐处理流程

```text
接收 API 请求
  ↓
解析结构化数据和图片列表
  ↓
图片预处理
  ↓
OCR 识别，保留文本、坐标、置信度
  ↓
企业微信 PC 布局解析
  ↓
提取顶部群名 / 10 位群号 / 发信者昵称 / 客户名 / 最新时间
  ↓
根据 task_type 进入对应任务规则
  ↓
与结构化数据比对
  ↓
计算最终置信度
  ↓
保存原图、OCR 原始结果、判断结果和人工审核结果
  ↓
返回 passed / need_manual_review / reasons / extracted / confidence
```

## 推荐 API 入参

```json
{
  "request_id": "optional-request-id",
  "group_name": "客户群-1234567890",
  "submitter_id": "销售A",
  "task_type": "quote_message",
  "customer_name": "Maggie",
  "submit_time": "2026/06/09 10:32:07",
  "images": [
    {
      "filename": "screenshot_001.jpg",
      "content": "base64 或 multipart 文件"
    }
  ]
}
```

## 推荐 API 出参

```json
{
  "request_id": "optional-request-id",
  "task_type": "quote_message",
  "passed": true,
  "need_manual_review": false,
  "final_confidence": 0.91,
  "result": {
    "group_code_match": true,
    "sender_match": true,
    "customer_match": true,
    "time_check": true,
    "task_check": true
  },
  "extracted": {
    "api_group_code": "1234567890",
    "screenshot_group_code": "1234567890",
    "api_sender": "销售A",
    "screenshot_sender": "销售A",
    "api_customer": "Maggie",
    "screenshot_customer": "长线商务多伦多Maggie",
    "latest_message_time": "6/8 10:32:07"
  },
  "confidence": {
    "ocr_confidence": 0.92,
    "layout_confidence": 0.87,
    "field_match_confidence": 0.95,
    "rule_confidence": 0.90
  },
  "reasons": [],
  "manual_review_reason": []
}
```

## 置信度分流原则

建议分为三档：

- `final_confidence >= 0.85`：可自动判断通过或不通过。
- `0.65 <= final_confidence < 0.85`：进入人工审核。
- `final_confidence < 0.65`：识别失败或进入人工审核。

注意：自动不通过也应建立在高置信度基础上。若是 OCR 未识别清楚导致字段缺失，应优先进入人工审核，而不是直接拒绝。

## 当前代码结构

当前项目中已有基础 OCR Agent 代码，后续会逐步从“机票代理截图 OCR”迁移为“企业微信截图 OCR 审核 Agent”。

```text
mission3/
├── README.md
├── MODULE_SPEC.md
├── module_prompts/
│   ├── module_00_project_context.md
│   ├── module_01_schemas.md
│   ├── module_02_image_preprocess.md
│   ├── module_03_ocr_engine.md
│   ├── module_04_wecom_layout_parser.md
│   ├── module_05_data_comparator.md
│   ├── module_06_task_rules.md
│   ├── module_07_confidence_review.md
│   ├── module_08_api_service.md
│   ├── module_09_storage_audit.md
│   └── module_10_tests_evaluation.md
├── requirements.txt
└── src/
    ├── __init__.py
    ├── config.py
    ├── image_processor.py
    ├── logger.py
    ├── main.py
    ├── ocr_engine.py
    ├── parser.py
    ├── scheduler.py
    ├── txt.txt
    └── validator.py
```

## 本地命令行使用方式

当前已有命令行入口仍然可用于基础 OCR 测试。

单张处理：

```bash
python src/main.py --mode single --image input_images/ticket.png
```

批量处理：

```bash
python src/main.py --mode batch --input input_images/
```

批量串行处理：

```bash
python src/main.py --mode batch --input input_images/ --no-parallel
```

后续当 API 服务模块完成后，本 README 需要补充 API 启动方式、请求示例和部署方式。

## 开发协作约定

后续每个会话开始时，Agent 应先读取：

1. `README.md`：了解项目目标、使用方式和整体流程。
2. `MODULE_SPEC.md`：了解模块边界、当前模块任务和禁止修改范围。
3. `module_prompts/module_00_project_context.md`：了解总 prompt 和协作规则。
4. 当前要开发模块对应的 `module_prompts/module_xx_*.md`。

每次会话应只编辑用户指定的模块，除非为了接口适配必须修改相邻模块。若需要跨模块修改，应先说明原因。
