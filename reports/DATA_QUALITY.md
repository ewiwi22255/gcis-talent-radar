# 資料品質報告

產生時間：2026-11-30 18:34（`python -m etl.run_real_etl` 自動產生）

## 總覽

| 狀態 | 表 | 列數 | 粒度 | 個資欄位 | 主鍵重複 |
|---|---|---|---|---|---|
| ✅ | `tc_labor_insurance_annual` | 713 | 臺南市 × 行業大類 × 單位類別 × 就保註記 × 年（每年 12 月） | 無 | 0 |
| ✅ | `tc_company_by_industry_monthly` | 11,025 | 臺南市 × 行業大類 × 月 × 指標（new/dissolved/existing） | 無 | 0 |
| ✅ | `tc_factory_district_industry_annual` | 22,126 | 臺南市行政區 × 製造業中類 × 年（民國） | 無 | 0 |
| ✅ | `tc_factory_district_total_annual` | 851 | 臺南市行政區 × 年（民國），製造業大類總計 | 無 | 0 |
| ✅ | `tc_factory_city_industry_annual` | 621 | 臺南市 × 製造業大類與中類 × 年（民國） | 無 | 0 |
| ✅ | `tc_factory_count_district_monthly` | 13,875 | 臺南市行政區 × 製造業中類 × 年底調查期（YYYY-12） | 無 | 0 |
| ✅ | `tc_factory_survey_city_annual` | 598 | 臺南市（全市）× 製造業中類 × 年 | 無 | 0 |
| ✅ | `tc_taiwanjobs_snapshot` | 2,279 | 快照日 × 職缺（查詢郵遞區號 × 職類） | 無 | 0 |
| ✅ | `tc_vocational_dept_annual` | 4,245 | 臺南市 × 學校 × 等級（普通科／專業群科／綜合高中／實用技能／進修部）× 群別 × 科別 × 學年 | 無 | — |
| ✅ | `tc_udb_dept_annual` | 10,936 | 臺南市 17 所大專（含設校區）× 系所 × 學制班別 × 學年 | 無 | 0 |
| ✅ | `tc_mfg_company_events_monthly` | 554 | 臺南市行政區 × 製造業中類 × 月 × 事件（new／dissolved／capital_increase） | 無 | 0 |
| ✅ | `tc_company_events_coverage_monthly` | 73 | 月 × 事件：臺南全部事件數與已判定產業別比例 | 無 | 0 |

## `tc_labor_insurance_annual`

- 粒度：臺南市 × 行業大類 × 單位類別 × 就保註記 × 年（每年 12 月）
- 來源：勞動部勞工保險局 勞工保險投保單位、人數及平均投保薪資原始統計資料；https://data.gov.tw/dataset/100999
- 列數：713
- 缺值欄位：無
- 臺南製造業受僱者（12 月）：2018-12 259,051、2019-12 257,564、2020-12 253,626、2021-12 251,946、2022-12 240,509、2023-12 234,173、2024-12 229,865、2025-12 227,722
- 註記：employee_scope=True：產業勞工、公司行號員工、其他事業員工；職業勞工不算
- 註記：臺南製造業受僱者口徑投保人數（12 月）：{'2018-12': 259051, '2019-12': 257564, '2020-12': 253626, '2021-12': 251946, '2022-12': 240509, '2023-12': 234173, '2024-12': 229865, '2025-12': 227722}
- 註記：加保、退保人數只是 12 月單月流量，不是全年
- 註記：平均投保薪資 ≠ 實領薪資

## `tc_company_by_industry_monthly`

- 粒度：臺南市 × 行業大類 × 月 × 指標（new/dissolved/existing）
- 來源：GCIS 公司登記新設立家數及實收資本額－按行業別及縣市別分（oid=01E5CFC6-9F09-4CB5-BE81-22B451E4B1BD）；GCIS 公司解散、撒銷及廢止家數及實收資本額－按行業別及縣巿別分（oid=795C3F99-6AF1-4F96-A944-CEEC36149272）；GCIS 公司登記現有家數及實收資本額－按行業別及縣市別（oid=ACA82CEE-1C9D-47F8-9E5F-1DE39D5EEAF9）
- 列數：11,025
- 缺值欄位：quality_flag 10,822
- 製造業 dissolved：173 期有值、0 期缺值（缺值被補成數字的筆數 0，應為 0）
- 製造業 existing：173 期有值、0 期缺值（缺值被補成數字的筆數 0，應為 0）
- 製造業 new：173 期有值、0 期缺值（缺值被補成數字的筆數 0，應為 0）
- 註記：new 來源缺月：無
- 註記：dissolved 來源缺月：無
- 註記：existing 來源缺月：無
- 註記：官方經濟部公司登記月報補回：['2014-11']（official_monthly_recovered，非推估）
- 註記：來源檔損毀（縣市名稱為亂碼，當作缺月）：['existing 2014-11']
- 註記：2012-06 以前只有孤立年底月份（isolated_before_series），建模排除
- 註記：行業名稱已去除全形分號與空白（例：公共行政及國防；強制性社會安全 → 公共行政及國防強制性社會安全）
- 註記：製造業異常候選：[{'metric': 'dissolved', 'year_month': '2013-08', 'companies': 77.0}, {'metric': 'new', 'year_month': '2016-04', 'companies': 15.0}, {'metric': 'new', 'year_month': '2022-03', 'companies': 66.0}]
- 註記：資本額單位：新台幣百萬元

## `tc_factory_district_industry_annual`

- 粒度：臺南市行政區 × 製造業中類 × 年（民國）
- 來源：經濟部統計處 工廠校正統計調查（EE520 InvestigateG）；https://service.moea.gov.tw/EE520/investigate/InvestigateG.aspx
- 列數：22,126
- 缺值欄位：employees 14,689、factories 8,251、employees_flag 7,437、factories_flag 13,875
- 37 區 × 26 中類 × 23 年
- 111 年各區加總 vs 全市調查：家數差 0，員工少 4.61%（未滿 4 家保密格）
- 112 年各區加總 vs 全市調查：家數差 0，員工少 4.38%（未滿 4 家保密格）
- 113 年各區加總 vs 全市調查：家數差 0，員工少 4.30%（未滿 4 家保密格）
- 員工數保密格占 29.1%
- 註記：年份：86–113，共 23 年；工商普查年（85、90、95、100、105、110）原站無資料
- 註記：factories_flag／employees_flag：suppressed_lt4＝未滿 4 家保密；no_value＝原站無數值
- 註記：科學園區、科技產業園區工廠已併入所在行政區

## `tc_factory_district_total_annual`

- 粒度：臺南市行政區 × 年（民國），製造業大類總計
- 來源：經濟部統計處 工廠校正統計調查（EE520 InvestigateG）；https://service.moea.gov.tw/EE520/investigate/InvestigateG.aspx
- 列數：851
- 缺值欄位：employees 80、employees_flag 771、factories_flag 851
- 註記：factories_flag／employees_flag：suppressed_lt4＝未滿 4 家保密；no_value＝原站無數值
- 註記：區位商數 LQ 的分母：各區細格有保密，自己加總湊不出總數，所以另取官方總計

## `tc_factory_city_industry_annual`

- 粒度：臺南市 × 製造業大類與中類 × 年（民國）
- 來源：經濟部統計處 工廠校正統計調查（EE520 InvestigateG）；https://service.moea.gov.tw/EE520/investigate/InvestigateG.aspx
- 列數：621
- 缺值欄位：employees 1、employees_flag 620、factories_flag 621
- 註記：factories_flag／employees_flag：suppressed_lt4＝未滿 4 家保密；no_value＝原站無數值
- 註記：區位商數 LQ 的分母：各區細格有保密，自己加總湊不出總數，所以另取官方總計

## `tc_factory_count_district_monthly`

- 粒度：臺南市行政區 × 製造業中類 × 年底調查期（YYYY-12）
- 來源：經濟部統計處 工廠校正統計調查（EE520 InvestigateG）；https://service.moea.gov.tw/EE520/investigate/InvestigateG.aspx
- 列數：13,875
- 缺值欄位：無
- 註記：資料來自經濟部 EE520（最新年份 2024 年，記為 2024-12）
- 註記：未滿 4 家保密格不補零，僅納入可公開之非保密列
- 註記：工廠家數 ≠ 職缺；只做現況描述，不做時間序列預測

## `tc_factory_survey_city_annual`

- 粒度：臺南市（全市）× 製造業中類 × 年
- 來源：經濟部統計處 工廠校正統計調查（EE520 InvestigateG）；https://service.moea.gov.tw/EE520/investigate/InvestigateG.aspx
- 列數：598
- 缺值欄位：employees 1
- 註記：全市層級，來自經濟部工廠校正統計調查（EE520）官方總計
- 註記：工商普查年停辦，該年無資料

## `tc_taiwanjobs_snapshot`

- 粒度：快照日 × 職缺（查詢郵遞區號 × 職類）
- 來源：勞動部勞動力發展署 台灣就業通職缺；https://data.gov.tw/dataset/44062；https://free.taiwanjobs.gov.tw/webservice_taipei/Webservice.ashx?city=15&zipno={郵遞區號}&count=1000&T=CSV
- 列數：2,279
- 缺值欄位：job_title 4、work_time 49、salary_min 162、salary_max 558、location_flag 2,230
- 快照 1 天：['2026-11-30']
- 註記：快照日期：['2026-11-30']（每天跑一次才會累積歷史）
- 註記：跨區重複的職缺已去除 0 筆
- 註記：location_flag：tainan_unspecified＝工作地點寫台南市不限；other_district／outside_tainan＝與查詢區不符
- 註記：不含工作內容全文（可能有聯絡資訊）
- 註記：只涵蓋在台灣就業通刊登的雇主，不是所有職缺

## `tc_vocational_dept_annual`

- 粒度：臺南市 × 學校 × 等級（普通科／專業群科／綜合高中／實用技能／進修部）× 群別 × 科別 × 學年
- 來源：教育部統計處 高級中等學校科別資料；https://stats.moe.gov.tw/files/opendata/base2.csv
- 列數：4,245
- 缺值欄位：無
- 註記：已排除附設國中部
- 註記：grade1–3_students：下一、二、三學年度的畢業生管線（不含轉學、休退學損耗）
- 註記：graduates_prev_year：該學年度資料所列的『上學年』畢業生數
- 註記：學校所在地為臺南市，學生不一定留在臺南就業

## `tc_udb_dept_annual`

- 粒度：臺南市 17 所大專（含設校區）× 系所 × 學制班別 × 學年
- 來源：教育部 大專校院校務資訊公開平臺 學1-1 在學學生數、學2-1 畢業生數（以系所統計）；原始檔：data/raw/moe_udb_cache/（沿用原始專案下載檔）
- 列數：10,936
- 缺值欄位：enrolled 1,206、graduates 2,239
- 註記：在學：106–114 學年；畢業：105–113 學年
- 註記：清單內但資料中沒有的學校：無
- 註記：系所代碼前碼對應教育部學科標準分類；系所 → 職類的對照尚未建立

## `tc_mfg_company_events_monthly`

- 粒度：臺南市行政區 × 製造業中類 × 月 × 事件（new／dissolved／capital_increase）
- 來源：GCIS 公司設立／解散／變更登記清冊（月份）；財政部 全國營業（稅籍）登記資料 BGMOPEN1；GCIS API 236EE382（營業項目）、FCB90AB1（營業項目→行業代碼）
- 列數：554
- 缺值欄位：無
- 註記：⚠ 產業別定義與 GCIS 官方統計不同：本表以稅籍『主要行業代號』判定（實際以製造業報稅者）；全市趨勢請用 tc_company_by_industry_monthly
- 註記：解散事件：判定率 < 80% 的月份不列入（解散公司不在稅籍，需 API 補查）
- 註記：事件月份以核准日期為準，不是清冊月份
- 註記：classified_share：該月臺南所有同類事件中已判定產業別的比例，偏低的月份中類數字會低估
- 註記：增資只計算前一筆資本額已知者；2013 年前設立且之後第一次出現就是變更的公司，第一次不計
- 註記：產業別依稅籍主要行業代號；稅籍查無者用第一順位營業項目轉換，精度較低（industry_source）

## `tc_company_events_coverage_monthly`

- 粒度：月 × 事件：臺南全部事件數與已判定產業別比例
- 來源：同上
- 列數：73
- 缺值欄位：無
- capital_increase：產業別判定率中位數 99%，最低 95%
- dissolved：產業別判定率中位數 0%，最低 0%
- new：產業別判定率中位數 92%，最低 85%
- 註記：用來判斷 tc_mfg_company_events_monthly 各月可信度
