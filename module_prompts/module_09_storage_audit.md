# 模块 9：持久化与审核记录模块 Prompt

本模块负责保存原图、OCR 原始结果、审核判断结果和人工审核结果。

## 建议路径

```text
src/storage/artifact_store.py
src/storage/result_store.py
```

当前项目简单阶段也可以先放在：

```text
src/storage.py
```

## 本模块职责

- 保存上传原图。
- 保存 OCR 原始结果。
- 保存布局解析结果。
- 保存字段比对结果。
- 保存任务规则结果。
- 保存最终审核结果。
- 预留人工审核结果回写能力。
- 按 request_id 或日期组织文件。

## 本模块不负责

- 不执行 OCR。
- 不解析布局。
- 不判断任务是否合规。
- 不计算置信度。

## 保存内容

用户已确认需要保存以下内容，用于后续优化：

1. 原图。
2. OCR 原始结果。
3. 判断结果。
4. 人工审核结果。

建议额外保存：

- API 原始入参。
- 图片质量结果。
- 布局解析结果。
- 字段比对结果。
- 任务规则结果。
- 错误日志或异常信息。

## 推荐目录结构

```text
artifacts/
  2026-06-09/
    request_xxx/
      input.json
      images/
        screenshot_001.jpg
        screenshot_002.jpg
      ocr.json
      layout.json
      compare.json
      rule.json
      final_result.json
      manual_review.json
```

## 人工审核结果

预留结构：

```json
{
  "request_id": "xxx",
  "manual_status": "approved",
  "manual_reviewer": "reviewer_id",
  "manual_reason": "人工确认截图有效",
  "review_time": "2026/06/09 12:00:00"
}
```

## 隐私与合规

企业微信截图可能包含客户信息，保存时应注意：

- 不要随意上传到外部服务。
- 后续可增加脱敏策略。
- 后续可增加保存周期和清理策略。

## 验收标准

- 每次审核可以追溯原图和中间结果。
- 文件路径和 request_id 可关联。
- 人工审核结果可回写或追加。
- 存储模块不包含业务判断逻辑。
