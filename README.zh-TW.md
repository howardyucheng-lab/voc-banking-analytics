# AI 驅動的客戶之聲分析｜從非結構化客訴中發掘營運改善機會

[English](README.md) · [模型評估](docs/evaluation-v2.2-latest.md) · [流程測試](docs/model-evaluation.md)

**客戶洞察 · 銀行營運分析 · Microsoft Power Platform**

## 1. 專案概覽

本原型利用 AI 擷取既有客訴分類未涵蓋的服務資訊，將非結構化客訴原文轉換為附有證據的結構化欄位，讓分析人員能依業務流程、服務痛點、重複聯繫提及與急迫程度進行比較。它的用途是找出反覆出現的服務問題，並協助人工營運調查；不是自動化客訴決策、根因確認，或單獨決定改善優先順序的系統。

180 筆商業展示資料中，172 筆完成分析，151 筆辨識出主要服務痛點，其中 Resolution Failure（補救未落實）62 筆，為最大類別。另一組 100 筆模型評估樣本產生 94 筆有效分析；與 AI 輔助、經人工核可的參考標籤相比，重複聯繫一致率為 95.74%，主要服務痛點一致率為 64.89%。因此，重複聯繫訊號獲得較強支持，痛點排名則必須經分析人員查核。

> **證據邊界：** 180 筆是開發、試行及早期評估期間的歷史快照（Dev01：10；Dev02：20；Pilot：100；Eval：50）。100 筆評估使用不同案件，ComplaintID 已離線核對且無重複。該評估曾用於模型迭代與選擇，不是完全獨立的最終盲測。早期 Dashboard 未使用受評估的 v2.2-latest 配置重新分析，後續模型可靠性不能直接套用至早期結果。本專案尚未驗證成本降低、工時節省、ROI 或客戶滿意度提升。

## 2. 我的角色與設計決策

我負責推進並整合商業分析、Power Platform 自動化、Power BI 報表與模型評估。核心設計原則是人機協作：AI 先整理證據，分析人員再判斷問題是否成立及後續行動。

關鍵決策包括：

- 保留原始客訴分類，另以服務痛點作為獨立分析維度；
- AI 判斷必須附原文證據，讓分析人員能回查客訴內容；
- 設置 F00「證據不足」與 Unknown，不強迫分類；
- 將拒答、無效輸出與較高風險案件標記人工覆核；
- 將模型評估紀錄與報表資料分開，避免版本比較覆寫早期結果；以及
- 同時報告有效輸出與全部案件的一致率，讓無效輸出保持可見。

## 3. 商業問題

既有客訴分類通常記錄涉及的銀行業務，卻未必呈現服務體驗，例如說明不清、客戶反覆處理，或補救承諾未落實。

| 模擬客訴 | 原始分類 | AI 衍生服務痛點 | 可調查環節 |
|---|---|---|---|
| 帳戶遭關閉，但沒有人說明原因。 | Closing an account | 資訊不透明 | 關戶說明 |
| 我被要求重新提交同樣的文件。 | Closing an account | 客戶反覆處理 | 文件要求 |
| 銀行承諾退還剩餘款項，但一直沒有入帳。 | Closing an account | Resolution Failure（補救未落實） | 承諾事項跟進 |

相近的原始分類背後，可能需要調查完全不同的流程。新增服務痛點維度後，分析人員能比較同一業務內及跨業務的服務問題，再回查客戶原文證據。

## 4. 解決方案架構

```mermaid
flowchart TD
    A[CFPB 客訴] --> B[Excel Online - RawComplaints]
    B --> C[Power Automate - 批次與防重複控制]
    C --> D[AI Builder - 客製化 Prompt 與 LLM]
    D --> E[結構化預測]
    E --> F[Power Automate - 驗證及覆核標記]
    F --> G[SharePoint - ComplaintInsights]
    G --> H[Power Query 與 Power BI]
    B --> I[Separate Model Evaluation - VoC 03 / 03B]
    I --> J[版本化 AI Builder Prompt]
    J --> K[SharePoint - EvaluationResults]
    K --> L[離線參考標籤比較]
    C -. 例外 .-> M[ProcessingErrors]
    F -. 例外 .-> M
    I -. 例外 .-> M
```

本方案包含 VoC 01 匯入、VoC 02 分析、獨立的 VoC 02B 作業分析原型，以及 VoC 03 / 03B 模型評估。流程在開發期間逐步演進，初期匯入流程也包含 AI 分析。

| 階段 | 實作方式 |
|---|---|
| 資料匯入 | Excel Online 保存客訴中繼資料與原文；Power Automate 讀取選定批次。 |
| 批次處理 | 手動觸發器、批次篩選、TopCount、逐筆處理、防重複查詢與並行控制。 |
| AI 擷取 | AI Builder 將每筆原文傳給客製化 LLM Prompt，依分類規則與 JSON Schema 提取資訊。 |
| 結果驗證 | Compose 驗證合法值與一致性，並記錄狀態及覆核需求。 |
| 資料儲存 | SharePoint 以 ComplaintInsights 保存報表結果、ProcessingErrors 保存技術例外、EvaluationResults 保存評估結果。 |
| 商業分析 | Power Query 正規化可辨識代碼並保留原始值；Power BI 提供量值、切片器、矩陣與個案證據。 |

## 5. AI 資訊擷取

客製化 Prompt 每次處理一筆客訴原文，回傳 13 個結構化欄位。受評估的 v2.2-latest 配置使用 GPT Chat Latest（`prod-gpt-6-chat`）。

Prompt 設計要求：

- 區分銀行事件與客戶描述的服務品質；
- 分別判斷情緒、急迫程度與重複聯繫，證據不足時保留 Unknown；
- 以不超過 35 個英文單字的連續原文片段支持判斷；以及
- 不虛構內部根本原因，也不直接決定補償。

只有當原文指出具體補救行動、補救承諾或客訴處理行動，並說明該行動未能解決問題、承諾未履行或問題再次發生時，才分類為 **Resolution Failure（F06）**。具體行動或承諾，以及處理失敗的證據，兩者缺一不可。

| 代碼 | 服務痛點 | 代碼 | 服務痛點 |
|---|---|---|---|
| F01 | 處理延遲 | F06 | 補救未落實（Resolution Failure） |
| F02 | 資訊不透明 | F07 | 作業錯誤 |
| F03 | 說法不一致 | F08 | 數位服務故障 |
| F04 | 客戶反覆處理 | F09 | 非預期費用 |
| F05 | 難以取得服務 | F10 | 其他服務痛點 |

**F00「證據不足」**是獨立的保留分類。系統選擇一個主要痛點，僅在有獨立證據時選填次要痛點；核心報表以主要痛點計算。歷史 Dashboard 的部分標籤可能比 Prompt 定義簡短。

<details>
<summary>範例：客訴原文轉換為結構化 JSON</summary>

模擬客訴：

> I called the bank twice to follow up. The bank confirmed it would refund the fee within five business days. Three weeks later I still have not received the refund.

示意輸出為人工撰寫，並非重新呼叫模型：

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

Resolution Failure 捕捉未履行的退款承諾，RepeatContact 則另外記錄客戶跟進。模型不替銀行做決策。

</details>

重複聯繫與未授權交易量值是客戶在原文中的提及，不是經銀行紀錄驗證的事件。Unknown 不等同確定沒有發生。

<details>
<summary>DAX 範例</summary>

```dax
Repeat Contact Rate =
DIVIDE([Repeat Contact Complaints], [AI Completed Complaints])
```

</details>

## 6. 商業洞察與 Dashboard

180 筆客訴為選定樣本而非隨機抽樣，不能代表三家銀行整體客訴結構。

| 指標 | 結果 |
|---|---:|
| 客訴總數 | 180 |
| 完成分析 | 172 |
| AI Analysis Coverage | 172/180（95.56%） |
| 已辨識主要服務痛點 | 151 |
| Friction Identification Rate | 151/172（87.79%） |
| 服務痛點類別 | 10 |
| Resolution Failure | 62/151（41.06%） |
| Repeat Contact Mention Rate | 87/172（50.58%） |
| Unauthorized Transaction Mention Rate | 59/172（34.30%） |
| High Urgency Flag Rate | 17/172（9.88%） |
| 待人工覆核 | 103/180（57.22%） |

Coverage、Identification Rate 與 Classification Agreement 是不同概念，不能混稱為 Accuracy。8 筆分析遭拒答；172 筆完成分析中，21 筆為 F00，151 筆分為 F01–F10。F00 不證明問題不存在。

### Executive Overview

![整體營運概覽](assets/dashboard/page-1.webp)

Resolution Failure（62 筆）與資訊不透明（29 筆）為主要痛點前兩名。分析人員可依件數與流程階段縮小調查範圍，再以原文證據核對內部服務紀錄。

### Customer Friction Analysis

![客戶服務痛點分析](assets/dashboard/page-2.webp)

62 筆 Resolution Failure 中有 40 筆提及重複聯繫，13 筆說法不一致中有 10 筆提及重複聯繫，支持進一步調查補救跟進與客服說明一致性。處理延遲有 3/8 筆高度急迫標記（37.5%），Resolution Failure 則為 5/62（8.1%）；小類別比例須謹慎解讀。

### Beyond Existing Complaint Categories

![原始客訴分類與主要服務痛點矩陣](assets/dashboard/page-3.webp)

原始分類 **Managing an account** 的 86 筆已辨識痛點案件中，36 筆為 Resolution Failure、12 筆為資訊不透明、10 筆為作業錯誤，顯示同一原始分類背後存在不同服務體驗。

### AI Governance & Operational Risk

![AI 治理與營運風險](assets/dashboard/page-4.webp)

8 筆分析遭拒答，103/180 筆待人工覆核，此快照未記錄無效輸出。57.22% 的覆核比例是重要營運限制；覆核時間、覆核價值與自動化效益均尚未量測。

截圖為早期報表的去識別化彙總摘錄。所有發現都是 AI 輔助調查線索，不是經核實的銀行失誤、銀行品質排名或已實現的服務改善。

## 7. 建議營運模式

以下人機協作流程僅為建議，**尚未在企業正式營運環境驗證**：

1. 每週或每月依服務痛點、重複聯繫提及與急迫程度檢視新增客訴。
2. 優先抽查 Resolution Failure 併同重複聯繫、高度急迫、拒答與無效輸出等較高風險組合。
3. 以原文證據核對內部服務紀錄，將確認成立的問題交給流程負責人。
4. 記錄確認成立、誤判、證據不足與改善行動。
5. 將人工確認標籤版本化，作為後續 Prompt 或模型變更的回歸測試資料。

正式導入前，應量測覆核時間、AI 用量成本、處理延遲，以及覆核實際改變決策的比例。

## 8. AI 可靠性與治理

### 流程控制

| 控制機制 | 實作方式 |
|---|---|
| 防重複 | AI 呼叫前查詢既有鍵值；評估鍵由 ComplaintID、Batch 與 PromptVersion 組成，重跑會跳過 AI 並保留原紀錄。 |
| 輸入與批次驗證 | 驗證批次、版本與筆數；非法輸入明確終止，並以並行控制規範循序處理。 |
| 輸出驗證 | 檢查欄位、合法分類與一致性，並記錄狀態、驗證原因及覆核標記。 |
| 錯誤處理 | Catch Scope 記錄個案、失敗動作、診斷資訊與 RunID；單筆失敗後可繼續處理，但仍須勾稽錯誤紀錄。 |
| 版本與用量紀錄 | EvaluationResults 以 27 欄映射記錄版本、模型、Tokens 與 Credits。 |

[匯入控制](docs/import-controls.md) · [品質檢查](docs/quality.md) · [RT12–RT17](docs/model-evaluation.md#workflow-and-operational-checks)。最新配置尚未重跑完整測試套件。

### Separate 100-Case Benchmark

受評估的 v2.2-latest 配置在 100 筆不同客訴上產生 94 筆有效分析、6 筆無效輸出與 0 筆拒答，紀錄使用 667 AI Builder Credits。6 筆無效輸出的次要痛點欄位均為 F00。

| 分類項目 | 相符筆數 | 有效輸出一致率 | 全部案件一致率 |
|---|---:|---:|---:|
| Process Stage | 85/94 | 90.43% | 85% |
| Repeat Contact | 90/94 | 95.74% | 90% |
| Unauthorized Transaction | 89/94 | 94.68% | 89% |
| Urgency | 76/94 | 80.85% | 76% |
| Primary Friction | 61/94 | 64.89% | 61% |

這些數字是與參考標籤的一致率，不是獨立驗證或雙人盲測。全部案件分母將無效輸出計為未相符。由於評估曾用於模型迭代與選擇，結果可能比完全獨立的最終測試樂觀。


**為什麼主要痛點一致率較低？** 此指標要求單一主要標籤完全相同，但一件客訴可能同時包含多個重疊痛點，次要痛點也不會獲得部分分數。已觀察到的型態包括資訊不透明被高估（AI 18 筆、參考標籤 9 筆）、作業錯誤被低估（14 對 19 筆），以及 Resolution Failure 總數同為 10 筆、實際卻只有 6 筆案件相符；一致率亦由 Batch 1 的 77.08% 降至 Batch 2 的 52.17%。由於參考標籤是 AI 輔助、經人工核可，而非雙人盲測，不一致可能同時反映分類邊界或標註模糊，以及模型錯誤。在未公開 confusion matrix 並完成個案錯誤檢視前，這些只能視為可能因素，不能宣稱為已證實根因。

### 商業洞察可靠性

對 94 筆有效案件進行離線分析，排除 F00 並將十類實質痛點重新正規化後：

- Spearman Rank Correlation：**0.786**
- Top-3 Overlap：**2–3/3**，受並列名次影響
- Top-5 Overlap：**3/5**
- Total Variation Distance（TVD）：**20.54%**

TVD 是分布距離，**1 − TVD 不是商業分析準確率**。High Urgency Precision 為 38.46%（5/13），Recall 為 71.43%（5/7），但參考標籤中的 High Urgency 只有 7 筆。

| 跨樣本穩定性 | Batch 1 | Batch 2 |
|---|---:|---:|
| Valid Outputs | 48/50 | 46/50 |
| Repeat Contact Agreement | 95.83% | 95.65% |
| Primary Friction Agreement | 77.08% | 52.17% |

重複聯繫辨識穩定，主要痛點一致率則有明顯差異。評估樣本中資訊不透明被高估（AI 18 筆、參考標籤 9 筆），但這項偏差屬於受評估配置與樣本，不能直接推論至早期 180 筆 Dashboard。整體而言，系統可協助初步找出調查主題；痛點分布、交叉分析與優先排序仍需人工查核。

此評估早於最後 F04 規則微調；因 AI 額度限制，完整回歸評估尚未完成。

[評估方法](docs/evaluation-v2.2-latest.md) · [商業洞察可靠性](docs/evaluation-v2.2-latest.md#business-insight-reliability) · [彙總配對資料](evaluation/holdout-100/pairs.csv) · [評估指標](evaluation/holdout-100/metrics.csv) · [歷史模型比較](docs/model-evaluation.md)

## 9. 限制與未來發展

本專案是整合商業分析、LLM 資訊擷取、低程式碼自動化、資料建模與 AI 品質評估的作品集原型。它展示附證據、有人工作業把關的營運探索，不是已驗證的自動客訴處理或案件優先排序系統。

主要限制包括：

- 180 筆為選定樣本且混合不同開發批次，不代表三家銀行整體客訴母體；
- 主要痛點一致率為 64.89%，且兩批評估樣本差異明顯；
- 180 筆中有 103 筆待人工覆核，覆核負擔與價值尚未量測；
- 100 筆評估曾用於模型迭代與選擇，參考標籤為 AI 輔助、經人工核可；
- 最新 F04 微調尚未完成完整回歸評估；
- 正式營運規模、工時節省、ROI 與客戶滿意度影響均未量測；以及
- 若使用銀行內部客訴，仍需個資遮罩、存取控制、資料保存、模型變更審核與稽核紀錄。

未來應先完成回歸測試、擴充人工確認的評估標籤、量測覆核時間與單位成本，並與分析人員驗證建議營運模式，再考慮自動分流或擴大部署。Copilot Studio Agent 是可能延伸方向，尚未實作。

儲存庫包含設計文件、去識別化 Dashboard 摘錄與彙總評估資料，不包含客訴原文、個案識別碼、租戶設定、憑證、可部署流程或本地 Power BI 專案。

資料來源：[CFPB Consumer Complaint Database](https://www.consumerfinance.gov/data-research/consumer-complaints/) 選定紀錄。
