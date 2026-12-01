"""
臺南市工廠家數與校正調查表（由經濟部統計處 EE520 臺南市 37 區正式調查資料整理）
- 產出 tc_factory_count_district_monthly（行政區 × 製造業中類，取最新調查年為 YYYY-12）
- 產出 tc_factory_survey_city_annual（全市 × 製造業中類 × 年）

說明：改版為臺南市範圍後，不再使用臺中市經發局專屬開放資料（174209／175730），
改由經濟部統計處全國一致的「工廠校正統計調查（EE520）」提供臺南市 37 區官方數值。
未滿 4 家保密格（suppressed_lt4）保留略過或留空，不補零。
"""
import pandas as pd

from config import PROCESSED_DATA_DIR
from engine.report_scenario import DIVISIONS
from etl.sources.common import write_processed
from etl.sources.moea_ee520 import SOURCE, URL


def fetch_all():
    """資料已由 moea_ee520 步驟下載，這裡不另外抓臺中市平台。"""
    return None


def transform():
    dist_path = PROCESSED_DATA_DIR / "tc_factory_district_industry_annual.csv"
    city_path = PROCESSED_DATA_DIR / "tc_factory_city_industry_annual.csv"
    if not dist_path.exists() or not city_path.exists():
        raise FileNotFoundError("請先執行 moea_ee520 ETL 產生臺南市工廠校正資料")

    dist = pd.read_csv(dist_path, dtype={"industry_code": str}, encoding="utf-8-sig")
    dist["div_code"] = dist["industry_code"].astype(str).str.zfill(2)
    dist["division"] = dist["div_code"].map(DIVISIONS)
    dist = dist[dist["division"].notna() & dist["factories"].notna()].copy()
    dist["year_month"] = dist["year"].astype(int).astype(str) + "-12"
    fc = (
        dist.assign(industry=dist["division"], factories=dist["factories"].astype(int))
        [["year_month", "district", "industry", "factories"]]
        .sort_values(["year_month", "district", "industry"])
        .reset_index(drop=True)
    )
    latest_year = int(dist["year"].max())
    write_processed(
        fc,
        "tc_factory_count_district_monthly",
        sources=[SOURCE, URL],
        grain="臺南市行政區 × 製造業中類 × 年底調查期（YYYY-12）",
        notes=[
            f"資料來自經濟部 EE520（最新年份 {latest_year} 年，記為 {latest_year}-12）",
            "未滿 4 家保密格不補零，僅納入可公開之非保密列",
            "工廠家數 ≠ 職缺；只做現況描述，不做時間序列預測",
        ],
    )

    city = pd.read_csv(city_path, dtype={"industry_code": str}, encoding="utf-8-sig")
    city = city[city["industry_code"].astype(str) != "C"].copy()
    city["div_code"] = city["industry_code"].astype(str).str.zfill(2)
    city["division"] = city["div_code"].map(DIVISIONS)
    city = city[city["division"].notna()].copy()
    sv = (
        city.assign(year=city["year"].astype(int), industry=city["division"])
        [["year", "industry", "employees", "factories"]]
        .sort_values(["year", "industry"])
        .reset_index(drop=True)
    )
    write_processed(
        sv,
        "tc_factory_survey_city_annual",
        sources=[SOURCE, URL],
        grain="臺南市（全市）× 製造業中類 × 年",
        notes=[
            "全市層級，來自經濟部工廠校正統計調查（EE520）官方總計",
            "工商普查年停辦，該年無資料",
        ],
    )
    return fc, sv


if __name__ == "__main__":
    transform()
