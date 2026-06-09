# 模块 10：测试、样本与评估模块 Prompt

本模块负责为企业微信截图 OCR 审核 Agent 建立测试样本、回归测试和准确率评估能力。

## 建议路径

```text
tests/
  test_schemas.py
  test_time_parser.py
  test_group_parser.py
  test_comparator.py
  test_rules.py

test_samples/
  README.md
  images/
  expected/
```

注意：只有用户明确要求时才创建测试样本说明文档或大量测试文件。

## 本模块职责

- 建立单元测试。
- 建立少量模拟 OCR blocks 测试。
- 建立真实截图样本评估流程。
- 统计自动通过、自动拒绝、人工审核比例。
- 统计误判案例。
- 为后续优化关键词、布局规则和 OCR 参数提供依据。

## 本模块不负责

- 不实现业务核心逻辑。
- 不修改生产规则，除非用户明确要求。
- 不保存真实客户隐私数据到不合适位置。

## 推荐测试优先级

1. 时间解析测试。
2. 10 位群号提取测试。
3. 客户名包含 / 后缀匹配测试。
4. 销售昵称匹配测试。
5. 报价数字和关键词判断测试。
6. 单聊左右消息判断测试。
7. 小程序和视频证据链判断测试。
8. 购买意向关键词判断测试。

## 样本标注建议

每个真实样本建议标注：

```json
{
  "sample_id": "sample_001",
  "task_type": "quote_message",
  "expected_passed": true,
  "expected_group_code": "1234567890",
  "expected_sender": "销售A",
  "expected_customer": "Maggie",
  "expected_time_check": true,
  "notes": "右侧销售气泡有报价数字"
}
```

## 评估指标

建议统计：

- OCR 成功率。
- 群号识别准确率。
- 客户名匹配准确率。
- 销售昵称匹配准确率。
- 时间识别准确率。
- 四类任务判断准确率。
- 自动审核通过率。
- 人工审核率。
- 错误拒绝率。
- 错误通过率。

## 验收标准

- 核心纯函数有单元测试。
- 模拟 OCR blocks 可以覆盖关键业务规则。
- 后续真实截图加入后，可以快速回归验证。
