# AI 客戶之聲分析｜從客訴文字找出營運改善機會

[English](README.md) · [評估方法與結果](docs/evaluation-v2.2-latest.md) · [歷史流程測試](docs/model-evaluation.md)

**客戶洞察 · 銀行營運分析 · Microsoft Power Platform**

本專案建立一套端到端的 AI 輔助分析系統，將非結構化銀行客訴轉為有文字佐證、可量化的分析資訊，協助客戶體驗與營運團隊辨認反覆發生的服務問題、理解客戶額外付出的處理成本，並支持流程改善的優先順序。

| 報表樣本 | AI 衍生洞察 | 獨立模型評估流程 |
|---|---|---|
| 三家美國大型銀行共 180 筆客訴 | 151 筆已識別主要服務痛點，涵蓋 10 種類型 | 100 筆中 94 筆有效分析，流程階段一致率 90.4%、重複聯繫一致率 95.7% |

報表與模型評估為不同樣本。以上為作品集原型的分析成果，並非銀行已實現的改善成效。

## 1. 商業問題｜既有客訴分類缺少什麼資訊？

銀行通常已透過客訴問卷或案件管理系統記錄產品、問題與子類別。這些欄位可以回答客戶主要投訴什麼銀行業務，卻不一定記錄服務過程中客戶遇到哪些障礙、是否需要反覆處理、原本承諾的補救措施是否落實，以及問題為何特別急迫。

例如，以下三筆客訴可能都被歸入相同的原始分類：

| 客戶原文（模擬情境） | 原始客訴分類 | AI 提取的服務痛點 | 可進一步檢視的營運環節 |
|---|---|---|---|
| 帳戶遭關閉，但一直沒有人解釋原因。 | Closing an account | 資訊不透明 | 關閉帳戶的說明是否充分 |
| 我已聯絡數次，還被要求重新提交同樣的文件。 | Closing an account | 客戶反覆處理 | 文件要求與重複處理流程 |
| 銀行承諾退還剩餘款項，但一直沒有入帳。 | Closing an account | 補救未落實 | 承諾事項的跟進機制 |

以上為模擬案例，非實際客訴紀錄。

本專案利用客戶已經提供的文字，在原始分類上增加客戶體驗的分析維度。營運分析師因此可以比較同一銀行業務下不同的服務問題，也可以跨原始分類尋找共同模式，並回到客戶原文查證判斷依據。AI 的作用是協助完成原本須逐筆閱讀和標註才能取得的分析欄位，使分散在文字中的經驗能進入商業分析流程。

## 2. 系統架構｜端到端資料處理與分析

整個營運處理流程由 Microsoft Power Platform 實現。Power Automate 負責流程調度，AI Builder 呼叫大型語言模型，SharePoint Lists 儲存分析紀錄，Power BI 則負責互動式商業分析。

```mermaid
flowchart TD
    A[CFPB 客訴紀錄] --> B[Excel Online - RawComplaints]
    B --> C[Power Automate - 批次控制與防重複]
    C --> D[AI Builder - 客製化 Prompt 與 LLM]
    D --> E[結構化預測與附加資訊]
    E --> F[Power Automate - 輸出驗證及覆核標記]
    F --> G[SharePoint - ComplaintInsights]
    G --> H[Power Query 與 Power BI]
    B --> I[獨立評估流程 - VoC 03 / 03B]
    I --> J[不同版本的 AI Builder Prompt]
    J --> K[SharePoint - EvaluationResults]
    K --> L[離線比較參考標籤與預測]
    C -. 例外 .-> M[ProcessingErrors]
    F -. 例外 .-> M
    I -. 例外 .-> M
```

上圖為資料處理的邏輯架構。開發期間逐步拆分及擴充流程，VoC 01 負責匯入（初期也包含 AI 分析），VoC 02 負責 AI 分析，VoC 02B 是另建的作業分析原型，VoC 03 / 03B 則用於獨立模型評估與 Holdout 驗證。現有 Dashboard 使用較早的 ComplaintInsights 報表快照。

### 各階段具體如何實現？

| 階段 | 實作方式 | 商業用途 |
|---|---|---|
| 1. 資料匯入 | 將選定的 CFPB 客訴整理至 Excel Online 的 `RawComplaints` 資料表，保留客訴編號、批次、銀行、日期、產品、問題、子類別及原文。Power Automate 使用 List rows present in a table 讀取批次。 | 保留原始客訴分類及情境。 |
| 2. 批次處理控制 | 使用手動觸發器、批次篩選、TopCount、逐筆迴圈，並檢查既有案件鍵值與並行設定。 | 避免不必要的重複分析及重複計數。 |
| 3. AI 語意分析 | 將 Narrative 以動態內容傳入 AI Builder 的 Run a prompt 動作。客製化 Prompt 定義分析任務、分類規則、證據要求與 JSON 輸出格式。 | 將文字轉為 13 個分析欄位，不需自行訓練大型語言模型。 |
| 4. 結果驗證 | 讀取預測物件中的 `structuredOutput`，檢查合法分類及欄位一致性，區分有效分析、拒答、無效輸出並產生覆核標記。 | 控制資料可用性並保留例外。 |
| 5. 結構化資料儲存 | 透過 SharePoint Create item 對應欄位，將分析結果、證據、覆核狀態與來源關聯儲存至 `ComplaintInsights`；技術錯誤寫入 `ProcessingErrors`，模型評估另存於 `EvaluationResults`。 | 建立可持續累積、查詢與追溯的資料集，避免評估重跑混入營運報表。 |
| 6. 商業分析 | 使用 Power Query 保留原始代碼並正規化可辨識的分類格式，以客訴事實表建立日期、銀行及分類分析視角，透過 DAX 度量值、切片器、矩陣、圖表與個案明細呈現。 | 從整體模式深入至個案證據，支援跨流程問題比較。 |

## 3. AI 如何將文字轉成有商業價值的資訊？

### AI Builder 與證據導向的 Prompt Engineering

本專案透過 AI Builder 的客製化 Prompt（Power Automate 中的 Run a prompt 動作）使用大型語言模型。一次輸入一筆客訴原文，回傳 JSON。不同 Prompt 版本用於逐步精緻化分類規則，模型比較則在獨立流程進行。v2.2-latest 的評估使用 GPT Chat Latest（紀錄的模型 ID 為 `prod-gpt-6-chat`）。

最重要的設計是將**客戶描述的銀行事件**與**客戶所描述的服務品質**分開判斷。因此規則要求 AI：

- 不因交易爭議遭拒或不利結果，就直接判定銀行服務失誤。
- 不因客戶遭遇損失，就直接判定其情緒為負面或問題高度急迫。
- 缺少充分資訊時保留 Unknown 或證據不足，不把未提及的事項當成確定沒有發生。
- F06（補救未落實）必須具備具體補救行動及其失敗的證據。
- 分開判斷重複聯繫與需要反覆處理問題的主要服務痛點。
- 佐證引文須取自原文的連續片段，每則不超過 35 個英文單字；可能的流程缺口與建議行動不得虛構銀行內部根本原因或承諾賠償。

這些是 Prompt 的設計要求，分類與引文是否正確仍需透過評估及人工查核確認。

### 十類服務痛點的設計

| 代碼 | 服務痛點 | 典型證據 |
|---|---|---|
| F01 | 處理延遲（Processing Delay） | 明確超出承諾處理期限 |
| F02 | 資訊不透明（Lack of Transparency） | 顧客明確指出欠缺說明或資訊 |
| F03 | 說法不一致（Inconsistent Communication） | 對同一事項收到互不相容的回答 |
| F04 | 客戶反覆處理（Repeated Customer Effort） | 為同一問題反覆聯繫、提交資料或重做步驟 |
| F05 | 難以取得服務（Service Accessibility） | 明確描述難以取得協助 |
| F06 | 補救未落實（Resolution Failure） | 承諾補救未完成，或修正措施未能解決問題 |
| F07 | 作業錯誤（Operational Error） | 具體描述錯誤處理或作業差異 |
| F08 | 數位服務故障（Digital Service Failure） | 描述數位服務本身出現故障 |
| F09 | 非預期費用（Unexpected Charges） | 未揭露或非預期的銀行收費 |
| F10 | 其他服務痛點（Other Service Friction） | 其他有明確證據的服務缺失 |
| F00 | 證據不足（Insufficient Evidence） | 無法確認具體服務缺失 |

F00 是證據不足的分類，不計入十類已識別的服務痛點。分析保留一個主要痛點；僅在有另一項獨立證據時選填次要痛點。核心商業指標採用主要痛點。歷史 Dashboard 部分標籤為分類名稱的簡寫。

### 實例｜客訴原文如何轉為可寫入 SharePoint 的 JSON？

**模擬輸入**

> I called the bank twice to follow up. The bank confirmed it would refund the fee within five business days. Three weeks later I still have not received the refund.

**示意輸出**（以人工撰寫的範例說明資料結構，並非本次重新呼叫模型所產生的結果）：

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

這些欄位提供機器可讀取的分析維度，同時保留查核分類依據所需的原文。此案例確實有重複聯繫，但主要服務痛點是承諾的退款未落實；原文沒有支持其他獨立服務痛點或立即財務困難的證據。建議行動是查核相關紀錄，而非直接替銀行決定是否退款。

### 從 AI 分析結果到 BI 指標

每筆分析紀錄對應一件客訴，並保留原始分類與 AI 衍生欄位。以重複聯繫比例為例，Power BI 透過 DAX 先計算有效分析及被標記為重複聯繫的件數，再計算比例。

```dax
AI Completed Complaints =
CALCULATE(
    [Total Complaints],
    FactComplaints[AnalysisStatus] = "Completed"
)

Repeat Contact Complaints =
CALCULATE(
    [AI Completed Complaints],
    FactComplaints[RepeatContact] = "Yes"
)

Repeat Contact Rate =
DIVIDE([Repeat Contact Complaints], [AI Completed Complaints])
```

此數字代表完成分析的案件中，AI 識別到重複聯繫的比例，並非所有銀行客戶實際重複聯繫的比率。Unknown 不能直接視為未重複聯繫。

## 4. 商業分析成果｜180 筆客訴中的營運洞察

互動報表涵蓋 Wells Fargo、JPMorgan Chase 與 Bank of America 的選定客訴樣本。

| AI 輔助分析指標 | 觀察結果 |
|---|---:|
| 報表客訴數 | 180 |
| 完成 AI 分析 | 172（95.56%） |
| 識別出主要服務痛點 | 151/172（87.79%） |
| 已識別的主要痛點種類 | 10 |
| 補救未落實占已識別主要痛點案件 | 62/151（41.06%） |
| 提及重複聯繫 | 87/172（50.58%） |
| 提及未授權交易 | 59/172（34.30%） |
| 標記高度急迫 | 17/172（9.88%） |

### 1. Executive Overview｜營運團隊應優先關注什麼？

![整體營運概覽](assets/dashboard/page-1.webp)

主要痛點件數最多的是補救未落實（62 筆），其次為資訊不透明（29 筆）。主管可利用痛點種類、業務流程及件數分布，先篩選值得調查的問題。

**可支持的營運行動：** 抽查標為補救未落實的原文，比對銀行承諾的補救措施、追蹤紀錄及實際結案狀態，將查證後的共同問題列入營運改善調查。

### 2. Customer Friction Analysis｜客戶的額外處理負擔與急迫性集中何處？

![服務痛點彙總視圖](assets/dashboard/page-2.webp)

透過流程階段與服務痛點矩陣找出值得調查的組合，再比較重複聯繫與高度急迫指標。

- **客戶處理負擔：** 62 筆補救未落實的主要痛點案件中，有 40 筆提及重複聯繫；13 筆說法不一致案件中，有 10 筆提及重複聯繫（76.9%）。可作為檢查服務溝通及補救跟進的線索。
- **急迫性：** 處理延遲 8 筆中有 3 筆標為高度急迫（37.5%）；補救未落實 62 筆中有 5 筆標為高度急迫（8.1%）。前者比例高，後者標記件數較高。管理者必須結合分母、件數與小樣本限制解讀。

**可支持的營運行動：** 選取圖表或矩陣中的組合，縮小個案明細範圍，抽閱原文及實際處理紀錄，再檢查通知機制、轉接步驟或補救措施的執行情況。

### 3. Beyond Existing Complaint Categories｜AI 帶來哪些原本沒有的洞察？

![原始客訴類別與主要痛點矩陣](assets/dashboard/page-3.webp)

在原始類別 **Managing an account** 的 86 筆已識別主要痛點案件中，36 筆被標為補救未落實、12 筆為資訊不透明、10 筆為作業錯誤。相同客訴類別背後其實存在不同服務體驗。

**可支持的營運行動：** 流程負責人可分別檢查補救跟進、說明品質、交易作業紀錄，而不是將所有帳戶管理客訴視為同一改善專案。完整報表提供經篩選的個案 evidence，供分析師回查原文。

這正是結合既有結構化資料與 AI 文字分析的價值：增加原本無法直接由既有分類取得的分析維度，支援根本原因調查，但不直接判定根本原因。

### 4. AI Governance & Operational Risk｜分析結果有多少可用？

![AI 治理彙總視圖](assets/dashboard/page-4.webp)

將分析完成率、拒答、輸出驗證及人工覆核需求分開觀察。180 筆報表紀錄中，172 筆完成、8 筆拒答、103 筆（57.22%）被標記需覆核且狀態仍為 Pending，該快照未記錄無效輸出。

**可支持的營運行動：** 估算覆核需求、檢查批次例外，再決定是否增加處理量。完成率與分類正確性必須分開衡量。

以上截圖為最後文字微調前的 180 筆 Dashboard 彙總區塊，已排除個案識別資訊及客訴原文。所有痛點與風險指標均為此選定樣本中的 AI 輔助判斷，尚未核實為銀行實際失誤，不代表全體客戶問題發生率、銀行整體品質排名或已實現的營運改善。

## 5. 自動化流程與防錯機制

Power Automate 流程透過下列機制提高批次處理的可重複性及可追溯性。

| 控制機制 | 實作方式及目的 |
|---|---|
| 防重複 | 呼叫 AI 前查詢既有 SharePoint 鍵值。評估流程以 ComplaintID、Batch、PromptVersion 組為 EvaluationKey，確保同一案件可保留各版本結果，並跳過相同版本的既有紀錄。重跑測試驗證未新增 AI 呼叫。 |
| 執行控制 | 在已設定的流程中控制觸發及迴圈並行；評估流程驗證批次、Prompt 版本與筆數，並檢查取得的紀錄數。非法輸入以 Terminate 明確結束。 |
| 結構化輸出驗證 | 使用 Compose 取得 `predictionOutput.structuredOutput`，驗證必要欄位、分類代碼及結構一致性，記錄 Completed、AIRefusal 或 InvalidOutput、驗證原因及覆核標記。 |
| 例外處理 | 設定 Catch Scope 在評估流程上游 Failed、Skipped 或 TimedOut 時執行，記錄個案關聯、失敗動作、診斷訊息與 RunID。即使整體 Flow 顯示成功，仍須勾稽錯誤清單。 |
| 版本與成本紀錄 | 根據版本選擇 AI Builder Prompt，將 13 個分析欄位加上識別資料、驗證及覆核狀態、模型名稱、Prompt/Completion Tokens、AI/Copilot Credits 等共 27 個映射欄位存入 EvaluationResults。 |

歷史回歸測試涵蓋防重複、非法輸入攔截、各版本獨立紀錄，以及單筆失敗後記錄例外並繼續處理下一筆。最終作業分析配置尚未重跑完整測試套件。[匯入控制](docs/import-controls.md) · [歷史品質測試](docs/quality.md) · [RT12–RT17 開發紀錄](docs/model-evaluation.md#workflow-and-operational-checks)。

## 6. AI 可靠性評估｜提取的資訊是否可靠？

兩組各 50 筆的 Holdout 客訴，使用 AI 輔助並經人工核可的參考標籤進行比較。獨立的 v2.2-latest 評估取得 94 筆有效分析、6 筆無效輸出、0 筆拒答，紀錄使用 667 AI Builder Credits。

| 分類項目 | 與參考標籤一致 | 有效分析一致率 | 全部 100 筆一致率 |
|---|---:|---:|---:|
| 銀行業務流程階段 | 85/94 | 90.4% | 85% |
| 重複聯繫 | 90/94 | 95.7% | 90% |
| 未授權交易 | 89/94 | 94.7% | 89% |
| 急迫程度 | 76/94 | 80.9% | 76% |
| 主要服務痛點 | 61/94 | 64.9% | 61% |

流程階段與重複聯繫的結果較能支持探索性分析；主要痛點的可靠性較低，應特別注意分類分布能否代表真實問題。急迫程度整體一致率也不足以證明自動分流的安全性。此次評估衡量與參考標籤的吻合程度，非對客訴真實性的獨立查證，亦非由兩位獨立標註者盲測取得的驗證結果。

全部 100 筆一致率將六筆無效輸出計為未命中。本次評估早於最後的 F04 規則微調；因 AI 額度限制，新修訂版尚未完成全量回歸測試。180 筆報表樣本亦未以後續版本重新分析。

可使用 Python 3.9+ 根據匿名彙總配對重算指標：

```sh
python evaluation/holdout-100/score.py
```

[評估方法與限制](docs/evaluation-v2.2-latest.md) · [匿名彙總配對](evaluation/holdout-100/pairs.csv) · [分類指標](evaluation/holdout-100/metrics.csv) · [歷史 V1/V2/V2.1 模型比較](docs/model-evaluation.md)

## 7. 專案成果與應用邊界

本作品集專案整合商業問題定義、LLM 資訊提取、低程式碼自動化流程、資料建模、互動視覺化與 AI 品質評估，目標為讓營運團隊更聚焦且有證據地調查客戶體驗與銀行服務流程。

目前為可展示的分析原型，尚未實測正式營運規模下的處理能力、工時節省、案件解決時間改善或投資報酬。作業分析原型也曾遇到 AI 額度限制。未來正式部署需具備適當租戶權限，另行進行獨立驗證，並評估人工覆核負擔與持續使用成本。Copilot Studio Agent 是可能的後續延伸方向，現階段尚未實作。

本儲存庫提供系統設計文件、去除個案資訊的報表摘錄，以及可重算的匿名彙總評估數據；未收錄個案原文、識別碼、租戶設定、憑證、可部署雲端流程或本地 Power BI 專案檔。

**資料來源：** [CFPB Consumer Complaint Database](https://www.consumerfinance.gov/data-research/consumer-complaints/) 選定樣本。
