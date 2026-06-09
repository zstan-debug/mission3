# 模块 4：企业微信布局解析模块 Prompt

本模块负责把 OCR blocks 解析为企业微信 PC 端截图中的业务布局信息。

## 当前路径

```text
src/parser.py
```

## 未来建议路径

```text
src/parser/wecom_layout_parser.py
src/parser/group_parser.py
src/parser/message_parser.py
src/parser/time_parser.py
src/parser/customer_parser.py
src/parser/sender_parser.py
```

## 本模块职责

- 根据 OCR 坐标解析顶部标题区域。
- 从顶部区域提取群名和 10 位群号。
- 判断文字位于左侧还是右侧。
- 聚合 OCR blocks 为聊天消息。
- 提取右侧消息上方销售昵称。
- 提取左侧消息上方客户昵称。
- 提取最新消息时间。
- 提取右下角客户名片候选文本。
- 输出布局结构化结果。

## 本模块不负责

- 不执行 OCR。
- 不和 API 数据做最终比对。
- 不判断某个任务是否合规。
- 不计算最终审核置信度。

## 输入

- OCR block 列表。
- 图片尺寸。
- 可选：截图类型或任务类型。

## 输出

```json
{
  "top_title": "客户群-1234567890",
  "group_code": "1234567890",
  "latest_message_time": "6/8 10:32:07",
  "latest_message_time_has_date": true,
  "messages": [
    {
      "side": "right",
      "sender": "销售A",
      "text": "这个价格是 3980",
      "time_text": "6/8 10:32:07",
      "confidence": 0.88
    }
  ],
  "right_bottom_card_texts": [],
  "layout_confidence": 0.85
}
```

## 关键业务规则

- 群名在截图顶部一定可见；不可见则不合规或人工审核。
- 10 位数字编码位于群名最后，但识别时以顶部区域最顶部的 10 位数字为群号编码。
- 多人发言时，发信者气泡靠右，其他人靠左。
- 如果销售昵称不显示，进入人工审核。
- 单聊中顶部必须显示客户名称。
- 右下角客户名片是单聊客户名的备用匹配来源。

## 时间解析要求

需支持：

```text
10:32
6/8 10:32:07
```

只有 `HH:MM` 的时间采用方案 B：不补全日期，标记为时间不确定，并交给人工审核或上层模块处理。

## 验收标准

- 可以提取顶部群号。
- 可以区分左右消息。
- 可以提取最下方最新消息时间候选。
- 可以输出销售昵称缺失、客户名缺失等布局告警。
- 不做最终合规判断。
