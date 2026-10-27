> 本文是 xTool 内部知识检索接口的接入说明原文，供 `collect_sources.py` 的 `xtool_kb_api` 资料源类型参考。
> 令牌由管理员颁发，只能放在环境变量或 `config/secrets.env`（已在 .gitignore），不得写进本文或任何配置。

# 知识检索接入文档

> 面向**外部 AI 助手 / 智能客服**的知识检索接口。你用平台颁发的消费端令牌鉴权，传入用户问题，
> 拿到带出处的知识片段（chunk），直接喂给大模型做答案生成与引用溯源。

---

## 1. 概述

接入方只需调用**一个端点**，传入用户问题，即可拿到与问题相关、带出处的知识片段：

- 平台内部做**混合检索**（关键词召回 + 语义召回），结果按相关度融合分**降序**返回。
- 默认返回是 **chunk 级**（内容片段），每条自带标题、目录出处、正文，便于你的大模型引用溯源。
- 检索策略、返回口径、可访问范围均由**平台与管理端配置**决定，接入方无需、也不能在请求里切换。

---

## 2. 接入前置：怎么拿到令牌

令牌**不能自助注册**，需要由知识库所在工作空间的**管理员**在管理端「消费者」页面为你登记一个消费端：

1. 管理员登记消费端，配置：
   - **名称**：消费方展示名。
   - **调用方标识**：你的 agent 标识（用于计量与审计）。
   - **授权范围**：你可以访问哪些知识库 / 目录。
2. 登记成功时**一次性**返回明文令牌（仅此一次，后续不可再取，请务必妥善保存）。
3. 把令牌放到每次请求的 `Authorization: Bearer <令牌>` 头里。

令牌可由管理员**轮转**或**撤销**，轮转 / 撤销后旧令牌立即失效——若调用突然返回 `401`，请联系管理员确认令牌状态。

---

## 3. 环境与地址

| 环境 | Base URL |
|---|---|
| 测试 | `https://dtc-api-test.xtool.com/divi-api` |
| 生产 | `https://dtc-api.xtool.com/divi-api` |

- **完整端点** = `Base URL` + `/api/v1/agent/knowledge:retrieve`
  - 测试：`https://dtc-api-test.xtool.com/divi-api/api/v1/agent/knowledge:retrieve`
  - 生产：`https://dtc-api.xtool.com/divi-api/api/v1/agent/knowledge:retrieve`
- 令牌**区分环境**：测试令牌只能用于测试环境，生产令牌只能用于生产环境。请先在测试环境联调通过，再切换到生产。

---

## 4. 鉴权

| 项 | 要求 |
|---|---|
| Header | `Authorization: Bearer <消费端令牌>` |
| 鉴权类型 | **消费端令牌**，不是用户登录态 |
| 缺失 / 格式错 / 失效 / 过期 / 已撤销 / 消费端被禁用 | `401 GATEWAY_TOKEN_INVALID`（不细分原因） |

**不要**带这些头（会被忽略）：

- `X-Workspace-Id`：工作空间只能由令牌决定，调用方无法指定。
- 用户登录态 Cookie / JWT：本端点不吃用户登录态，带也没用。

---

## 5. 端点与请求

```
POST {Base URL}/api/v1/agent/knowledge:retrieve
Content-Type: application/json
Authorization: Bearer <消费端令牌>
```

### 请求体

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `query` | string | ✅ | 用户问题原文。非空，首尾空格会被去除。 |
| `top_k` | int | ❌ | 期望返回的 chunk 条数上限。`0` / 缺省 → 取服务端默认值；超过服务端上限会被自动截断。 |
| `scope` | array | ❌ | **本次检索的范围收窄**（见 §8）。缺省 / 空 = 用令牌授权的完整范围。只能在令牌授权范围内**收窄**，越界部分被忽略（**绝不扩权**）。 |
| `disambiguation` | object | ❌ | **判别信号**，从用户问题抽取的产品型号 / 错误码，用于剔除已知不匹配的知识（见下方「`disambiguation`：判别信号」）。缺省 = 行为与现状完全一致。 |

**故意不支持的字段**（安全约束，见 §7 / §8）：

- `mode`（检索模式）/ `filters`（过滤条件）/ `workspace_id`（工作空间）：均由服务端按令牌与固定口径决定，调用方不能指定。
- **返回粒度**：由管理端为你的消费端配置，请求里带也不生效——要换粒度请联系管理员。

### `disambiguation`：判别信号（可选）

`disambiguation` 是**可选**字段，**不传时行为与现状完全一致**。它让你把从用户问题里抽取到的产品型号 / 错误码顺带传给平台，减少跨型号 / 跨错误码的错误召回：

```jsonc
{
  "query": "我的机器一直报E5，怎么退货",
  "disambiguation": {                  // 可选：调用方从用户问题抽取的判别信号
    "product_models": ["X1 Pro"],      // 产品/型号，原始写法即可
    "error_codes": ["E5"]              // 错误码，原始写法即可
  }
}
```

| 字段 | 类型 | 说明 |
|---|---|---|
| `disambiguation.product_models` | string[] | 产品 / 型号，**原始写法即可**（用户怎么写就怎么传）。 |
| `disambiguation.error_codes` | string[] | 错误码，**原始写法即可**。 |

要点：

- **传原始写法即可**：你不需要知道、也不需要对齐平台内部的产品 / 错误码词表，平台负责把你传的原始文本做**别名归一化**后再匹配。
- **过滤语义是「排除已知不匹配」**：平台只剔除**明确标注了其他**产品 / 错误码的知识；**未打标（通用）知识永远保留**——不会因为你传了型号 / 错误码就漏掉通用文档。
- **fail-safe**：某个值在平台词表里找不到对应项时，该值会被直接忽略（不过滤、不报错），检索照常执行。
- **每个数组上限 32 个**，超出部分被截断。
- **响应结构无变化**，无需额外适配返回结果处理逻辑。

建议：调用方（如客服 agent）在调用前顺带从用户问题里抽取产品型号 / 错误码传入，可显著减少跨型号 / 跨错误码的错误召回（例如避免把 A 产品的 E5 故障说明误召回给正在问 B 产品 E5 的用户）。

### 示例

```bash
# 用令牌授权的完整范围检索
curl -X POST https://dtc-api.xtool.com/divi-api/api/v1/agent/knowledge:retrieve \
  -H "Authorization: Bearer $CONSUMER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query": "蓝牙连不上怎么办", "top_k": 10}'

# 本次只在令牌已授权范围内的某个知识库 / 目录里检索（收窄）
curl -X POST https://dtc-api.xtool.com/divi-api/api/v1/agent/knowledge:retrieve \
  -H "Authorization: Bearer $CONSUMER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query": "蓝牙连不上怎么办", "top_k": 10,
       "scope": [{"kb_id": "2001", "collection_ids": ["4001"]}]}'

# 附带判别信号，减少跨型号/跨错误码的误召回
curl -X POST https://dtc-api.xtool.com/divi-api/api/v1/agent/knowledge:retrieve \
  -H "Authorization: Bearer $CONSUMER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query": "我的机器一直报E5，怎么退货", "top_k": 10,
       "disambiguation": {"product_models": ["X1 Pro"], "error_codes": ["E5"]}}'
```

---

## 6. 响应

统一信封 `{code, message, data}`，成功 HTTP 200。

### 6.1 响应结构

```jsonc
{
  "code": "OK",
  "message": "",
  "data": {
    "total": 12,                 // 候选池内 distinct knowledge 数（≠ len(results)，见 §7.1）
    "degraded": false,           // 召回降级：语义召回失效、结果仅关键词召回（见 §6.3）。正常为 false
    "rerank_degraded": false,    // 精排降级：结果未经相关度过滤（见 §6.3）。正常为 false
    "llm_rerank_degraded": false,// 二段精排降级（见 §6.3）。正常为 false
    "results": [                 // 按相关度融合分降序的 chunk 列表
      {
        "knowledge_id":    "1234567890",   // 字符串化 ID（防 JS 精度丢失）
        "version_no":      3,              // 发布版本号（见 §7.2）
        "title":           "mBot 蓝牙连接故障排查",
        "kb_id":           "2001",         // 归属知识库 ID（字符串）
        "kb_name":         "mBot 售后知识库",  // 归属知识库展示名
        "collection_path": "技术支持/故障排查",  // 知识所在目录层级（引用溯源用）
        "chunk_path":      "第2节 重置蓝牙",     // chunk 在文档内的标题路径
        "chunk":           "长按电源键 5 秒重置蓝牙模块...",  // 喂给大模型的正文片段
        "disclosure":      "public",       // 披露级别元数据（仅展示用，不作访问控制）
        "score":           0.842,          // 相关度融合分（仅用于本次结果内排序）
        "images": [                         // chunk 关联的图片引用（可空数组）
          // 平台资源：长期稳定、可直接打开、可随对话历史保存（见 §6.5）
          {"url": "https://dtc-api.xtool.com/divi-api/public/v1/assets/kVe3rXq7Zt9Lm2Pw8sQbHA",
           "label": "电源键位置"}
        ],
        "url": "https://<知识门户域名>/knowledge/1234567890?from=portal",  // 知识门户可打开链接（见字段说明）
        // ↓ 以下三个字段按需出现（见 §6.4）：
        "content_scope": "full",            // chunk 字段实际承载粒度：neighbor|full；缺省 = 单命中块
        "source_url": "https://support.example.com/faq/123",  // 来源页 URL；非爬虫收录的知识无此字段
        "truncated": true                   // full 原文超上限被截断；未截断 / 非 full 条目无此字段
      }
    ]
  }
}
```

### 6.2 字段语义

| 字段 | 类型 | 含义与用途 |
|---|---|---|
| `knowledge_id` | string | chunk 所属知识的唯一 ID（序列化为字符串，防精度丢失）。 |
| `version_no` | int | 该知识的**发布版本号**。你拿到 `v=3`，下次取到 `v=4` 即知该知识被重新发布过，可据此刷新本地缓存（见 §7.2）。 |
| `title` | string | 知识标题（取自发布版）。 |
| `kb_id` | string | 归属知识库 ID（字符串）。少数情况下可能为空串，做空值兜底即可。 |
| `kb_name` | string | 归属知识库展示名，供答案标注「来自哪个知识库」；解析不到时为空串。 |
| `collection_path` | string | 知识所在目录层级路径（如 `技术支持/故障排查`），用于答案引用标注出处。 |
| `chunk_path` | string | 该 chunk 在文档内的标题路径（如 `第2节 重置蓝牙`），更细粒度定位。 |
| `chunk` | string | **喂给大模型的正文片段**。已剥离 HTML，图片引用替换为 `[图: label]` 占位。 |
| `disclosure` | string | 披露级别元数据（如 `public` / `internal_only`）。**仅元数据展示用，访问控制不靠它**（靠令牌授权的知识库 / 目录范围）。 |
| `score` | float | 相关度融合分。跨查询不可比，仅用于本次结果内排序。 |
| `images` | array | chunk 关联的图片引用，可空数组。`label` 为语义描述（可空串）。见 §6.5 关于图片链接的接入建议。 |
| `url` | string | 知识在**知识门户**的可打开链接，供你把「引用来源的可打开链接」回复给用户。平台未配置门户域名时为空串。打开者需在知识归属的工作空间登录且有权限，否则可能 404 / 无权。 |
| `content_scope` | string? | `chunk` 字段实际承载的内容粒度（见 §6.4）：`neighbor`=已拼接相邻块；`full`=知识级完整原文。**缺省（无此字段）= 单命中块。** |
| `source_url` | string? | 该知识经站点爬虫收录时的**来源页原始 URL**，供引用「原始出处」或让用户点开源站。非爬虫收录的知识无此字段。 |
| `truncated` | bool? | 仅 `content_scope=full` 条目可能出现：原文超出上限被截断时为 `true`。可经 `url` / `source_url` 二次取全文。 |

### 6.3 降级信号

平台检索恒走两段精排（相关度精排 + LLM 二段精排），无需你在请求里开关任何东西。对在线依赖（语义嵌入、精排）做 **fail-open**：依赖失效时不阻断取数、按可用能力返回结果，并把降级事实透传给你，供你判断本次结果质量。三位正交，可能同时为 true；正常调用三位均为 false。

| 字段 | 含义 | 建议处理 |
|---|---|---|
| `degraded` | **召回降级**：语义召回失效，本次仅关键词召回。 | 结果仍可用，但语义相关度下降；可据此提示或触发人工兜底。 |
| `rerank_degraded` | **精排降级**：平台的相关度精排本次失败，结果**未经相关度过滤**（若配了相关度阈值，本次阈值保护失效）。 | 结果条数可能偏多；对相关度敏感的场景谨慎使用。 |
| `llm_rerank_degraded` | **二段精排降级**：本次二段精排失败 / 超时，回退到一段精排序。 | 结果仍经一段精排；对排序质量敏感场景可留意。 |

> 相关度阈值过滤由管理端为你的消费端配置，你无法在请求里指定，也不需要——检索范围与策略均由令牌所属消费端的配置决定。

### 6.4 返回粒度

管理端可为你的消费端配置**返回粒度**，决定每条结果 `chunk` 字段承载多少内容。**粒度是消费端配置属性，请求里不能指定。**

| 配置值 | 行为 | 条目上的标记 |
|---|---|---|
| `chunk`（默认） | 只返回命中的内容片段。 | 无 `content_scope` 字段 |
| `neighbor` | 命中块拼接前后相邻块，补齐被切断的上下文；相邻命中拼接范围重叠时**合并为一条**。 | `content_scope: "neighbor"`（无邻居可拼的单块仍无该字段） |
| `full` | 结果按知识折叠去重后的**前 5 篇**返回完整原文（超上限按字符边界截断并置 `truncated: true`）；第 6 篇起维持 chunk 级条目。 | `content_scope: "full"`（top5）/ `"neighbor"` 或省略（其余，按实际拼接） |

注意事项：

- `neighbor` / `full` 模式下 `len(results)` 可能**小于** `top_k`（合并 / 折叠所致）；不要假设两模式 `results` 等长。
- 正文始终在 `chunk` 字段，无需处理第二个内容字段；靠 `content_scope` 区分承载粒度。

### 6.5 图片链接的接入建议

`images[].url` 与正文里的图片引用都是**可直接打开的 https 链接，且长期稳定**——可以随对话历史一起保存，不会过期。平台侧在访问时才做鉴权与重定向，你不需要携带任何凭证（**消费方令牌不要放进图片 URL**，它是机对机的服务端凭证）。

接入时注意三点：

- **可以落库 / 存进对话历史。** 这是与旧版行为的关键差别：早期返回的是短期签名直链，存下来第二天就打不开；现在的链接不再有这个问题。
- **知识撤回后其图片链接会失效（返回 404）。** 撤回是内容治理的正常动作，请对图片加载失败做静默降级（隐藏图片或仅显示 `label` 文本），不要向终端用户报错。同一张图若还被其他仍在发布的知识引用，那些链接不受影响。
- **在浏览器里直接打开链接会触发下载而非预览**（平台对私有资源统一按附件下发）。用 `<img>` / markdown 图片语法渲染不受影响；如果你的产品需要「点开大图预览」，请自行用 `<img>` 承载，不要依赖直接跳转链接。

极少数情况下 `images[].url` 可能是空串（资源暂不可用），按「无图」处理即可，`label` 仍可用于文字描述。外部采集来源的图片是原站 https URL，行为不变。

---

## 7. 关键语义说明

### 7.1 `total` ≠ `len(results)`

| 字段 | 量的东西 | 受 `top_k` 截断？ |
|---|---|---|
| `total` | 候选池内 **distinct knowledge 数**（去重后的知识篇数） | ❌ 不受 |
| `len(results)` | 实际返回的 **chunk 条数** | ✅ 受 `top_k` 截断 |

**怎么用**：`len(results)` 是实际拿到、喂大模型用的 chunk 数；`total` 是「本次查询理论上能参考的知识规模」，适合做「还有更多相关结果」提示或角标，**不要**拿来当数组长度。

### 7.2 `version_no` 含义

- 每次审核通过发布 → `version_no + 1`，生成一条不可变版本快照。
- 对你的价值：**版本号变化 = 知识内容已更新**，可据此刷新本地缓存或触发重新生成。

---

## 8. 请求级范围收窄（`scope` 参数）

调用方可在请求体带 `scope`，**在令牌已授权的范围内进一步缩小**本次检索的库 / 目录：

```jsonc
"scope": [
  { "kb_id": "2001", "collection_ids": ["4001"] },  // 只查 kb 2001 的目录 4001
  { "kb_id": "2002", "collection_ids": [] }          // kb 2002 整库（若令牌授权整库）
]
```

服务端把请求 `scope` 与令牌授权范围**求交**：

| 令牌授权 | 请求 | 生效 |
|---|---|---|
| 某 KB 整库 | 给该 KB + 目录 | 收窄到请求目录 |
| 某 KB 整库 | 只给该 KB | 整库（不收窄） |
| 某 KB 限目录 {A,B} | 只给该 KB | {A,B}（不能扩成整库） |
| 某 KB 限目录 {A,B} | 给 {B,C} | {B}（交集；C 越界忽略） |
| 某 KB 限目录 {A,B} | 给 {C} | 该 KB 无有效目录，被整条忽略 |
| 令牌未授权的 KB | 给该 KB | 整条忽略（越权红线） |
| — | 不传 `scope` / 空数组 | 用令牌授权的完整范围 |

要点：

- **只能收窄、不能扩权**：请求指定令牌未授权的库 / 目录一律被忽略，绝不放大范围。
- **越界静默忽略**：超出授权的部分不报错、也不在响应里提示。若指定的库 / 目录**全部**越界 → 求交为空 → 返回空结果（`results: []`），不报错。
- **畸形 id 忽略（fail-closed）**：格式非法的 `kb_id` / `collection_id` 直接跳过；若某 KB 声明了 `collection_ids` 但其中**全部非法**，该 KB 被判为「无有效目录 → 整条忽略」，**不会**退化成「该 KB 整库」——收窄失败只会让你拿到更少、绝不因打字错拿到更多。
- **发了 `scope` 就按收窄处理，绝不回落全量**：即便所有条目都越界 / 畸形被剔光，也返回空结果，而**不是**当作「没发 scope」去查完整范围。想要完整范围就**不要发** `scope` 字段。

---

## 9. 错误处理

统一信封，HTTP 状态做粗类、`code` 字段做精确原因。

| HTTP | `code` | 触发条件 | 建议处理 |
|---|---|---|---|
| 200 | `OK` | 成功 | — |
| 400 | `VALIDATION_FAILED` | body 非法 JSON / `query` 为空 | 修请求，不重试 |
| 401 | `GATEWAY_TOKEN_INVALID` | 缺 `Authorization` / 非 `Bearer ` 前缀 / 令牌无效 / 过期 / 已撤销 / 消费端被禁用 | 联系管理员重发或刷新令牌 |
| 503 | `GATEWAY_RETRIEVAL_UNAVAILABLE` | 检索服务暂不可用或超时 | 服务端**不自行降级**，由你决定是否重试；建议指数退避 |

> - 取数**不限额**，无 `429`。
> - 每次调用（成功与失败）都会被平台记录，管理端可在消费端详情查看调用情况。
> - 非 2xx 时 `data` 不存在，错误细节看 `message`。

---

## 10. 接入示例

### 10.1 最小调用（Python）

```python
import httpx

def retrieve(client, token: str, query: str, top_k: int = 10) -> dict:
    r = client.post(
        "/api/v1/agent/knowledge:retrieve",
        headers={"Authorization": f"Bearer {token}"},
        json={"query": query, "top_k": top_k},
        timeout=15,
    )
    r.raise_for_status()
    return r.json()["data"]

# 使用（生产环境）
with httpx.Client(base_url="https://dtc-api.xtool.com/divi-api") as client:
    data = retrieve(client, CONSUMER_TOKEN, "蓝牙连不上")
    for c in data["results"]:
        print(f"[{c['title']}] {c['chunk_path']}")
        print(c["chunk"])
    print(f"返回 {len(data['results'])} 个 chunk，候选知识共 {data['total']} 篇")
```

### 10.2 组装大模型 Prompt（典型用法）

```python
def build_prompt(query: str, data: dict) -> str:
    ctx = "\n\n".join(
        f"[来源 {i+1}] {c['title']} > {c['chunk_path']}\n{c['chunk']}"
        for i, c in enumerate(data["results"])
    )
    return (
        "你是客服助手，根据以下知识片段回答用户问题。"
        "回答末尾用 [来源 n] 标注引用。\n\n"
        f"【知识片段】\n{ctx}\n\n"
        f"【用户问题】\n{query}"
    )
```

### 10.3 重试策略（针对 503）

```python
import time
import httpx

def retrieve_with_retry(client, token, query, top_k=10, max_retries=3):
    for attempt in range(max_retries + 1):
        try:
            return retrieve(client, token, query, top_k)
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 503 and attempt < max_retries:
                time.sleep(0.5 * (2 ** attempt))
                continue
            raise
```

---

## 11. FAQ

**Q：我能指定这次只查某个知识库 / 目录吗？**
A：能，但**只能在令牌已授权的范围内收窄**——用请求体的 `scope` 参数（见 §8）。指定令牌未授权的库 / 目录会被静默忽略（不扩权、不报错）。要放大授权范围只能联系管理员改消费端配置。

**Q：`total` 为什么比 `len(results)` 大？**
A：`total` 是去重后的知识篇数，`len(results)` 是 `top_k` 截断后的 chunk 条数。见 §7.1。

**Q：同一篇知识的多个 chunk 都会返回吗？**
A：默认（`chunk` / `neighbor` 粒度）会。同一篇知识若多个片段都进了高分段会各自返回，你可以在客户端按 `knowledge_id` 自行去重。`full` 粒度下前 5 篇已按知识折叠。

**Q：`disclosure` 字段能用来过滤吗？**
A：不能。它仅作元数据返回，访问控制靠令牌绑定的知识库 / 目录范围。要调整可见范围，联系管理员改令牌授权。

**Q：图片链接会过期吗？能存进对话历史吗？**
A：不会过期，可以存。链接长期稳定，平台在访问时才鉴权重定向。唯一会失效的情形是该知识被撤回（返回 404），请对图片加载失败做静默降级。详见 §6.5。

**Q：`disambiguation` 里的产品型号 / 错误码要跟平台词表对齐写法吗？**
A：不需要，传用户问题里的原始写法即可，平台负责别名归一化。某个值平台词表未收录时会被直接忽略（不过滤、不报错），检索照常执行；不传该字段则行为与现状完全一致。

**Q：令牌过期了怎么办？**
A：联系管理员刷新，管理员会拿到新的明文令牌给你。旧令牌立即失效。