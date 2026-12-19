# AI 客戶之聲分析｜從客訴文字找出營運改善機會

[English](README.md) · [模型評估](docs/evaluation-v2.2-latest.md) · [流程測試](docs/model-evaluation.md)

**客戶洞察 · 銀行營運分析 · Microsoft Power Platform**

透過端到端 AI 輔助分析流程，將非結構化銀行客訴轉為有文字佐證的商業洞察，協助營運團隊辨認反覆出現的服務問題，規劃流程改善的優先順序。

| 報表樣本 | AI 衍生洞察 | 獨立的模型評估流程 |
|---|---|---|
| 三家美國大型銀行，180 筆客訴 | 151 筆已識別主要服務痛點，涵蓋 10 類 | 100 筆中 94 筆有效分析，流程階段一致率 90.4%、重複聯繫一致率 95.7% |

報表及評估為不同樣本。以上為原型分析結果，非銀行已實現的改善成效。

## 1. 商業問題｜既有客訴分類的局限

既有客訴問卷或案件系統可以記錄客戶投訴的銀行業務。然而，客戶原文往往包含結構化欄位未涵蓋的服務體驗，例如說明不清、反覆處理或補救承諾未落實。

| 模擬客訴 | 原始分類 | AI 提取的服務痛點 | 可調查的營運環節 |
|---|---|---|---|
| 帳戶遭關閉，但沒有人說明原因。 | Closing an account | 資訊不透明 | 關戶說明 |
| 我被要求重新提交同樣的文件。 | Closing an account | 客戶反覆處理 | 文件要求 |
| 銀行承諾退還剩餘款項，但一直沒有入帳。 | Closing an account | 補救未落實 | 承諾事項跟進 |

AI 利用客戶已提供的文字，補充既有分類的分析維度。營運團隊可比較相同業務中的不同服務問題、跨業務尋找共同模式，再回查個案證據，減少逐筆建立分析標籤的需求。

## 2. 端到端系統架構

```mermaid
flowchart TD
    A[CFPB 客訴] --> B[Excel Online - RawComplaints]
    B --> C[Power Automate - 批次控制與防重複]
    C --> D[AI Builder - 客製化 Prompt 與 LLM]
    D --> E[結構化預測]
    E --> F[Power Automate - 驗證及覆核標記]
    F --> G[SharePoint - ComplaintInsights]
    G --> H[Power Query 與 Power BI]
    B --> I[獨立評估 - VoC 03 / 03B]
    I --> J[版本化 AI Builder Prompt]
    J --> K[SharePoint - EvaluationResults]
    K --> L[離線參考標籤比較]
    C -. 例外 .-> M[ProcessingErrors]
    F -. 例外 .-> M
    I -. 例外 .-> M
```

上圖為邏輯架構。開發流程包含 VoC 01 匯入（初期也包含 AI 分析）、VoC 02 分析、另建的 VoC 02B 作業分析原型及 VoC 03 / 03B 模型評估。

| 階段 | 實作方式 |
|---|---|
| 資料匯入 | Excel Online 保存原始客訴編號、銀行、日期、產品、問題、子類別及原文；Power Automate 透過 List rows present in a table 讀取批次。 |
| 批次控制 | 手動觸發器、批次篩選、TopCount、逐筆迴圈、防重複查詢與並行控制。 |
| AI 分析 | AI Builder 的 Run a prompt 動作將客訴文字傳給客製化 LLM Prompt，依分類規則及 JSON 格式提取資訊。 |
| 結果驗證 | Compose 讀取結構化預測，檢查合法值及欄位一致性，記錄分析完成、拒答、無效輸出與覆核需求。 |
| 資料儲存 | SharePoint Create item 寫入 ComplaintInsights；ProcessingErrors 記錄技術例外，EvaluationResults 隔離模型比較結果。 |
| 商業分析 | Power Query 保留原始代碼並正規化可辨識的分類格式；Power BI 透過客訴事實表、DAX、切片器、矩陣及個案證據進行分析。 |

## 3. AI 如何提取商業資訊？

### 證據導向的 Prompt Engineering

AI Builder 的客製化 Prompt 每次輸入一筆客訴，回傳 13 個結構化欄位。不同 Prompt 版本逐步精緻化分析規則；v2.2-latest 評估使用 GPT Chat Latest（`prod-gpt-6-chat`）。

- 區分銀行事件與客戶描述的服務品質，不因不利結果或爭議遭拒直接認定服務失誤。
- 分別判斷情緒、急迫程度及重複聯繫，資訊不足時保留 Unknown。
- F06 必須有具體補救行動及補救失敗的證據。
- 引用連續原文片段作佐證（每則不超過 35 個英文單字），不得虛構內部根本原因或直接決定補償。

### 十類服務痛點

| 代碼 | 服務痛點 | 代碼 | 服務痛點 |
|---|---|---|---|
| F01 | 處理延遲 | F06 | 補救未落實 |
| F02 | 資訊不透明 | F07 | 作業錯誤 |
| F03 | 說法不一致 | F08 | 數位服務故障 |
| F04 | 客戶反覆處理 | F09 | 非預期費用 |
| F05 | 難以取得服務 | F10 | 其他服務痛點 |

**F00 — 證據不足（Insufficient Evidence）** 為另外的保留分類。系統選擇一個主要痛點，僅在有另一項獨立證據時選填次要痛點，核心報表指標沿用主要痛點。歷史報表部分標籤為分類名稱的簡寫。

### 實例｜原文轉換為 JSON

模擬客訴：

> I called the bank twice to follow up. The bank confirmed it would refund the fee within five business days. Three weeks later I still have not received the refund.

示意輸出（人工撰寫的範例，非本次重新呼叫模型）：

```json
{
  "Summary": "The customer reports an approved fee refund that remains outstanding three weeks later despite follow-up calls.",
  "ProcessStage": "Dispute Resolution",
  "Sentiment": "Neutral",
  "PrimaryFriction": "F06",
  "SecondaryFriction": "None",
  "RepeatContact": "Yes",
  "UnauthorizedTransaction": "Unknown",
  "Urgency": "Medium",
  "FrictionEvidence": "The bank confirmed it would refund the fee within five business days. Three weeks later I still have not received the refund.",
  "SecondaryEvidence": "",
  "UrgencyEvidence": "Three weeks later I still have not received the refund.",
  "PotentialProcessGap": "The reported missed refund commitment may indicate a gap in tracking promised corrective actions.",
  "RecommendedAction": "Verify the refund approval, payment status and follow-up records for the promised deadline."
}
```

此例將承諾未落實標為主要痛點 F06，另以 RepeatContact 記錄客戶的跟進。AI 提供可統計的欄位、原文佐證及查核建議，不替銀行做出決策。

例如 Power BI 使用 DAX 計算重複聯繫提及比例：

```dax
Repeat Contact Rate =
DIVIDE([Repeat Contact Complaints], [AI Completed Complaints])
```

分子為已完成分析且 RepeatContact = Yes 的件數，分母為完成分析的件數。Unknown 不等同確定未重複聯繫。

## 4. 商業分析成果｜180 筆客訴

選定樣本來自 Wells Fargo、JPMorgan Chase 與 Bank of America。

| AI 輔助分析指標 | 觀察結果 |
|---|---:|
| 客訴總數 | 180 |
| 完成分析 | 172（95.56%） |
| 已識別主要服務痛點 | 151/172（87.79%） |
| 已識別痛點種類 | 10 |
| 補救未落實占已識別痛點案件 | 62/151（41.06%） |
| 提及重複聯繫 | 87/172（50.58%） |
| 提及未授權交易 | 59/172（34.30%） |
| 標記高度急迫 | 17/172（9.88%） |

**為什麼 180 筆只識別出 151 筆？** 其中 8 筆 AI 拒答；172 筆完成分析的案件中，有 21 筆因 AI 未找到足夠的具體服務痛點證據而標為 F00，剩餘 151 筆被分為 F01–F10。87.79% 是完成分析案件的痛點識別比例，不代表準確率或召回率。F00 亦不能證明問題不存在，仍可能有 AI 漏判的情況。

### 1. Executive Overview｜營運改善優先順序

![整體營運概覽](assets/dashboard/page-1.webp)

主要痛點以補救未落實（62 筆）及資訊不透明（29 筆）最多。營運團隊可透過件數分布及業務流程篩選重點，抽查客戶原文與實際服務紀錄，再決定應優先投入的改善資源。

### 2. Customer Friction Analysis｜客戶處理負擔與急迫性

![服務痛點彙總視圖](assets/dashboard/page-2.webp)

62 筆補救未落實中有 40 筆提及重複聯繫；13 筆說法不一致中有 10 筆提及重複聯繫。這些線索支持進一步檢查補救跟進與客服說明的一致性。處理延遲有 3/8 筆（37.5%）高度急迫標記，補救未落實則有 5/62 筆（8.1%）。比例與件數提供不同的調查優先方向，小樣本須謹慎解讀。

### 3. Beyond Existing Complaint Categories｜超越原始分類

![原始客訴類別與主要痛點矩陣](assets/dashboard/page-3.webp)

原始類別 **Managing an account** 的 86 筆已識別痛點案件中，36 筆被標為補救未落實、12 筆為資訊不透明、10 筆為作業錯誤。同一原始類別背後存在不同服務體驗。分析師可透過篩選後的個案明細及原文佐證，分別調查補救跟進、服務說明及作業紀錄。

### 4. AI Governance & Operational Risk｜監控分析可用性

![AI 治理彙總視圖](assets/dashboard/page-4.webp)

追蹤分析完成、拒答、輸出驗證及人工覆核需求。報表有 8 筆拒答、103 筆待覆核，未記錄無效輸出，可支持估算覆核量及調查批次例外。

截圖為最後文字微調前的報表彙總區塊，已排除個案識別資訊及原文。上述均為選定樣本中的 AI 輔助調查線索，並非經核實的銀行實際失誤、銀行品質排名或已實現的營運改善。

## 5. 自動化流程與防錯機制

| 控制機制 | 實作方式 |
|---|---|
| 防重複 | AI 呼叫前查詢既有鍵值；評估以 ComplaintID、Batch、PromptVersion 組成 EvaluationKey。重跑測試確認相同鍵值不新增 AI 呼叫且不覆寫原紀錄。 |
| 輸入及批次驗證 | 評估流程檢查批次、版本、筆數與實際取得筆數，非法輸入明確終止；並行控制規範已設定流程的循序執行。 |
| 輸出驗證 | 讀取 `predictionOutput.structuredOutput`，驗證必要欄位、合法分類及一致性，記錄 Completed、AIRefusal、InvalidOutput、驗證原因及覆核標記。 |
| 例外處理 | Catch Scope 記錄個案關聯、失敗動作、診斷資訊及 RunID，已測試單筆失敗後繼續處理下一筆。即使 Flow 整體成功仍須勾稽錯誤清單。 |
| 版本及用量紀錄 | EvaluationResults 的 27 欄映射記錄各版本分析結果、模型、Prompt/Completion Tokens 及 AI/Copilot Credits。 |

[匯入控制](docs/import-controls.md) · [歷史品質測試](docs/quality.md) · [RT12–RT17](docs/model-evaluation.md#workflow-and-operational-checks)。最新配置尚未重跑完整測試套件。

## 6. AI 可靠性評估

獨立的 v2.2-latest 評估以 100 筆 Holdout 客訴與 AI 輔助、經人工核可的參考標籤比較，產生 94 筆有效分析、6 筆無效輸出、0 筆拒答，紀錄使用 667 AI Builder Credits。

| 分類項目 | 與參考標籤一致 | 有效分析一致率 | 全部 100 筆一致率 |
|---|---:|---:|---:|
| 銀行業務流程階段 | 85/94 | 90.4% | 85% |
| 重複聯繫 | 90/94 | 95.7% | 90% |
| 未授權交易 | 89/94 | 94.7% | 89% |
| 急迫程度 | 76/94 | 80.9% | 76% |
| 主要服務痛點 | 61/94 | 64.9% | 61% |

主要痛點的分類可靠性仍較低，解讀彙總分布時應查核原文。本評估衡量參考標籤一致性，非獨立查證或雙人盲測。急迫度一致率亦不足以證明自動分流安全；全部 100 筆的分母將無效輸出計為未命中。

此評估早於最後 F04 規則微調，AI 額度限制導致完整回歸測試尚未完成。較早的 180 筆報表也未以後續模型重新生成。

可用 Python 3.9+ 重算匿名彙總配對指標：

```sh
python evaluation/holdout-100/score.py
```

[評估方法](docs/evaluation-v2.2-latest.md) · [匿名彙總配對](evaluation/holdout-100/pairs.csv) · [分類指標](evaluation/holdout-100/metrics.csv) · [歷史模型比較](docs/model-evaluation.md)

## 7. 專案成果與應用邊界

目前為整合商業分析、LLM 資訊提取、低程式碼自動化、資料建模及 AI 品質評估的可展示原型。尚未實測正式營運規模下的處理能力、工時節省或投資報酬。作業分析原型曾遇到 AI 額度限制；Copilot Studio Agent 為可能的後續延伸方向，尚未實作。

儲存庫提供設計文件、去除個案資訊的報表摘錄及可重算彙總評估資料，未包含個案原文、識別碼、租戶設定、憑證、可部署雲端流程或本地 Power BI 專案。

資料來源：[CFPB Consumer Complaint Database](https://www.consumerfinance.gov/data-research/consumer-complaints/) 選定樣本。
