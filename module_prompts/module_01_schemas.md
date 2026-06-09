# 模块 1：数据结构与 Schema Prompt

本模块用于统一企业微信截图 OCR 审核 Agent 的所有数据结构。

## 建议路径

优先新增或维护：

```text
src/schemas.py
```

未来如果项目 API 化，可迁移为：

```text
src/api/schemas.py
src/ocr/ocr_types.py
```

## 本模块职责

- 定义 API 入参结构。
- 定义 OCR block 结构。
- 定义布局解析结果结构。
- 定义消息结构。
- 定义字段比对结果结构。
- 定义任务规则结果结构。
- 定义最终审核结果结构。
- 定义任务类型枚举。
- 定义人工审核原因、合规原因、置信度字段。

## 本模块不负责

- 不执行 OCR。
- 不解析图片布局。
- 不进行业务规则判断。
- 不执行模糊匹配算法。
- 不启动 HTTP 服务。

## 推荐任务类型枚举

```text
mini_program_and_video
quote_message
single_chat
purchase_intent_followup
```

## 推荐核心数据结构

### API 请求

字段：

- `request_id`
- `group_name`
- `submitter_id`
- `task_type`
- `customer_name`
- `submit_time`
- `images`

### OCR Block

字段：

- `text`
- `confidence`
- `box`
- `center_x`
- `center_y`
- `width`
- `height`

### 消息 Message

字段：

- `side`：`left` / `right` / `unknown`
- `sender`
- `text`
- `time_text`
- `time_has_date`
- `confidence`
- `blocks`

### 布局结果 LayoutResult

字段：

- `top_title`
- `group_code`
- `latest_message_time`
- `latest_message_time_has_date`
- `messages`
- `right_bottom_card_texts`
- `layout_confidence`

### 最终审核结果 ReviewResult

字段：

- `request_id`
- `task_type`
- `passed`
- `need_manual_review`
- `final_confidence`
- `result`
- `extracted`
- `confidence`
- `reasons`
- `manual_review_reason`

## 输入

- 项目业务规则文档。
- 现有代码中的数据格式。

## 输出

- 稳定的数据结构定义。
- 供 OCR、parser、rules、compare、confidence、api 模块共同使用。

## 边界要求

- 第一版可以使用 `dataclass`，不强制引入 Pydantic。
- 如果要做 FastAPI，后续可将 API 入参/出参迁移到 Pydantic。
- 字段命名要稳定，避免后续模块频繁改接口。
- 不要把业务判断逻辑写进 schema。

## 验收标准

- 后续模块可以直接引用这些结构。
- 数据结构能表达 OCR 坐标、置信度和人工审核原因。
- 四类任务都可以使用同一套最终审核结果结构返回。
