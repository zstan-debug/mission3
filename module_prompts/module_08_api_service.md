# 模块 8：API 服务模块 Prompt

本模块负责将 OCR 审核能力封装成 API 服务。

## 建议路径

```text
src/api/routes.py
src/api/schemas.py
src/api/app.py
```

当前项目简单阶段也可以先放在：

```text
src/api_server.py
```

## 本模块职责

- 提供 HTTP API。
- 接收结构化数据。
- 接收一张或多张截图。
- 校验请求字段。
- 调用调度 / 审核流程。
- 返回统一 JSON 结果。

## 本模块不负责

- 不直接执行 OCR 细节。
- 不直接解析企业微信布局。
- 不直接实现四类任务规则。
- 不直接计算字段匹配算法。

## 推荐接口

### POST `/review`

请求方式可选：

1. `multipart/form-data`：适合真实图片上传。
2. `application/json` + base64：适合系统间调用。

## 推荐入参

```json
{
  "request_id": "xxx",
  "group_name": "客户群-1234567890",
  "submitter_id": "销售A",
  "task_type": "quote_message",
  "customer_name": "Maggie",
  "submit_time": "2026/06/09 10:32:07",
  "images": []
}
```

## 推荐出参

```json
{
  "request_id": "xxx",
  "task_type": "quote_message",
  "passed": true,
  "need_manual_review": false,
  "final_confidence": 0.91,
  "result": {},
  "extracted": {},
  "confidence": {},
  "reasons": [],
  "manual_review_reason": []
}
```

## 性能要求背景

- 每天可能约 2000 份截图需要审核。
- 高峰期为每天 10 点到 14 点。
- 高峰期约 1000 条截图。
- 测试阶段暂不强制极限响应速度。
- 后续应考虑批量处理和并发。

## 文件保存要求

用户已确认需要保存：

- 原图。
- OCR 原始结果。
- 判断结果。
- 人工审核结果。

这些数据用于后续优化和人工审核反馈闭环。

## 验收标准

- API 能接收结构化数据和图片。
- API 能返回统一审核结果。
- 参数错误时返回清晰错误信息。
- API 层不混入业务规则细节。
