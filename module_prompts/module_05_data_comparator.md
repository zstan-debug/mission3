# 模块 5：数据比对模块 Prompt

本模块负责将截图解析结果与 API 传入的结构化数据进行字段比对。

## 建议路径

```text
src/compare/data_comparator.py
src/compare/fuzzy_matcher.py
```

当前项目简单阶段也可以先放在：

```text
src/comparator.py
```

## 本模块职责

- 从 API `group_name` 中提取 10 位群号。
- 比对 API 群号与截图顶部群号。
- 比对 API `submitter_id` 与截图销售昵称。
- 比对 API `customer_name` 与截图客户名候选。
- 判断最新消息时间是否在 `submit_time` 前 24 小时内。
- 输出字段比对结果和字段匹配置信度。

## 本模块不负责

- 不执行 OCR。
- 不解析 OCR 坐标。
- 不判断报价、小程序、视频、购买意向任务本身是否完成。
- 不计算最终置信度。

## 输入

- API 结构化数据。
- 布局解析结果。

## 输出

```json
{
  "group_code_match": true,
  "sender_match": true,
  "customer_match": true,
  "time_check": true,
  "field_match_confidence": 0.93,
  "reasons": [],
  "manual_review_reason": []
}
```

## 群号比对规则

- API 群号从 `group_name` 中提取 10 位数字。
- 截图群号从顶部区域提取。
- 二者必须完全一致。
- 如果截图群号缺失但 OCR 置信度低，进入人工审核。
- 如果截图群号高置信度且明确不一致，可判定不合规。

## 销售昵称比对规则

- API 字段：`submitter_id`。
- 截图字段：右侧销售消息上方昵称。
- 支持完全匹配、包含匹配、模糊匹配。
- 如果截图中销售昵称不显示，进入人工审核。

## 客户名比对规则

- API 字段：`customer_name`。
- 截图候选：顶部单聊客户名称、左侧气泡上方客户备注名、右下角客户名片。
- 支持：
  - 完全匹配
  - 包含匹配
  - 后缀匹配
  - 模糊匹配

示例：

```text
截图：长线商务多伦多Maggie
API：Maggie
结果：匹配
```

## 时间比对规则

业务要求：截图最新消息时间必须在任务提交时间前一天之内。

推荐判断：

```text
submit_time - 24小时 <= latest_message_time <= submit_time
```

如果截图时间只有 `HH:MM`：

- 采用方案 B。
- 不使用 `submit_time` 日期补全。
- `time_check` 返回 `unknown`。
- 加入人工审核原因。

## 验收标准

- 所有字段比对返回明确状态：`true` / `false` / `unknown`。
- 能说明不匹配原因。
- 能说明进入人工审核原因。
- 不直接执行任务规则判断。
