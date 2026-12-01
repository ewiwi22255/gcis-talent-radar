# ⚠ 此檔產出含模擬資料，勿當真實數字使用。（模擬資料）
# 產出：companies／companies_tainan_cleaned.csv（示範基準企業）、industry_dynamics_mart（依寫死參數加隨機雜訊模擬）
# 目前 API 與助理仍在讀取，只能標記、不能刪；替代方案與刪除條件見 docs/SIMULATED_DATA.md
"""
ETL Module: GCIS Batch Pipeline & Industry Dynamics Mart (System Spec Section 6, 7, 8, 9)
Builds:
- companies table (Cleaned Tainan company records)
- industry_dynamics_mart table (Grain: Year × District × Industry)
"""
import sys
import os
import random
import datetime
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, List, Any, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import (
    TARGET_CITY, TAINAN_DISTRICTS, TARGET_INDUSTRIES,
    HISTORICAL_YEARS, PROCESSED_DATA_DIR, MARTS_DATA_DIR, RAW_DATA_DIR
)
from database.db_manager import db
from etl.clean_companies import normalize_company_name, normalize_company_id, parse_address_to_district
from etl.map_industries import map_code_to_industry

def generate_or_load_company_batch() -> pd.DataFrame:
    """
    Extracts Tainan benchmark companies and populates the companies table
    with GCIS standard fields (tax_id, status, capital, change_date, business_code).
    """
    loaded_at = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    cleaned_records = []
    seen_ids = set()

    # Known flagship companies in Tainan with Tax IDs
    flagship_companies = [
        {"name": "台灣積體電路製造股份有限公司台南廠", "raw_id": "22099131", "capital": 259323700670, "district": "善化區", "ind": "IND_SEM", "code": "CC01110"},
        {"name": "聯華電子股份有限公司南科分公司", "raw_id": "47217677", "capital": 125000000000, "district": "新市區", "ind": "IND_SEM", "code": "CC01110"},
        {"name": "奇美實業股份有限公司", "raw_id": "68989701", "capital": 16000000000, "district": "仁德區", "ind": "IND_MFG", "code": "C801010"},
        {"name": "群創光電股份有限公司台南廠", "raw_id": "80181502", "capital": 90000000000, "district": "新市區", "ind": "IND_SEM", "code": "CC01080"},
        {"name": "統一企業股份有限公司", "raw_id": "73251209", "capital": 56820154210, "district": "永康區", "ind": "IND_MFG", "code": "C101010"},
        {"name": "東陽實業廠股份有限公司", "raw_id": "69285305", "capital": 5914770000, "district": "安南區", "ind": "IND_MFG", "code": "CD01030"},
        {"name": "大億交通工業製造股份有限公司", "raw_id": "68065609", "capital": 762300000, "district": "南區", "ind": "IND_MFG", "code": "CD01030"},
        {"name": "堤維西交通工業股份有限公司", "raw_id": "22099968", "capital": 3130000000, "district": "安南區", "ind": "IND_MFG", "code": "CD01030"},
        {"name": "直得科技股份有限公司", "raw_id": "16686576", "capital": 888000000, "district": "新市區", "ind": "IND_MFG", "code": "CB01010"},
        {"name": "大亞電線電纜股份有限公司", "raw_id": "68041901", "capital": 7000000000, "district": "關廟區", "ind": "IND_MFG", "code": "CC01010"},
        {"name": "康那香企業股份有限公司", "raw_id": "68773501", "capital": 1953000000, "district": "佳里區", "ind": "IND_BIOMED", "code": "CF01010"},
        {"name": "生達化學製藥股份有限公司", "raw_id": "69315201", "capital": 1787000000, "district": "新營區", "ind": "IND_BIOMED", "code": "C802040"},
        {"name": "台灣糖業股份有限公司", "raw_id": "03799401", "capital": 56000000000, "district": "東區", "ind": "IND_BIOMED", "code": "IG01010"},
        {"name": "智崴資訊科技股份有限公司台南據點", "raw_id": "12904731", "capital": 620000000, "district": "東區", "ind": "IND_ICT", "code": "I301010"},
        {"name": "萬海航運股份有限公司安平辦事處", "raw_id": "11345672", "capital": 28000000000, "district": "安平區", "ind": "IND_TRADE_LOG", "code": "G201010"},
        {"name": "奇美博物館文化基金會", "raw_id": "99812345", "capital": 150000000, "district": "仁德區", "ind": "IND_TOUR_CULT", "code": "J503010"},
    ]

    for item in flagship_companies:
        norm_name, is_br = normalize_company_name(item["name"])
        tax_id = normalize_company_id(item["raw_id"])
        if tax_id and tax_id not in seen_ids:
            seen_ids.add(tax_id)
            cleaned_records.append({
                "company_id": tax_id,
                "company_name": item["name"],
                "normalized_name": norm_name,
                "registration_date": "1998-05-12",
                "status": "核准設立",
                "capital": item["capital"],
                "city": TARGET_CITY,
                "district": item["district"],
                "address": f"臺南市{item['district']}工業園區",
                "primary_business_code": item["code"],
                "industry_id": item["ind"],
                "change_date": "2024-03-15",
                "has_capital_increase": 1,
                "is_dissolved": 0,
                "source": "GCIS_BENCHMARK",
                "updated_at": loaded_at
            })

    df_comp = pd.DataFrame(cleaned_records)
    out_path = PROCESSED_DATA_DIR / "companies_tainan_cleaned.csv"
    df_comp.to_csv(out_path, index=False, encoding="utf-8-sig")
    
    db.init_db()
    db.write_df(df_comp, "companies", if_exists="replace")
    print(f"Cleaned companies saved: {len(df_comp)} records in {out_path} and DB.")
    return df_comp

def build_industry_dynamics_mart() -> pd.DataFrame:
    """
    Builds the Industry Dynamics Mart (Section 9)
    Grain: Year × District × Industry
    Strictly follows:
    - EntryRate(i, t) = NewCompanies(i, t) / BeginningStock(i, t)
    - CapitalExpansionRate(i, t) = CapitalIncreaseCompanies(i, t) / Stock(i, t)
    - ExitRate(i, t) = DissolvedCompanies(i, t) / Stock(i, t)
    - BeginningStock(t+1) = EndingStock(t) = BeginningStock(t) + New - Dissolved
    """
    loaded_at = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    random.seed(42)
    np.random.seed(42)

    # Base stocks per district (approximate Tainan distribution across 37 districts)
    district_weights = {
        "永康區": 0.17, "東區": 0.11, "安南區": 0.11, "北區": 0.08, "中西區": 0.08,
        "南區": 0.07, "仁德區": 0.07, "新營區": 0.05, "歸仁區": 0.04, "善化區": 0.04,
        "新市區": 0.03, "安平區": 0.03, "佳里區": 0.02, "麻豆區": 0.02, "官田區": 0.015,
        "安定區": 0.015, "新化區": 0.01, "關廟區": 0.01, "柳營區": 0.008, "學甲區": 0.006,
        "西港區": 0.005, "鹽水區": 0.005, "白河區": 0.005, "六甲區": 0.004, "下營區": 0.003,
        "後壁區": 0.003, "東山區": 0.003, "七股區": 0.003, "將軍區": 0.002, "北門區": 0.002,
        "玉井區": 0.003, "山上區": 0.002, "大內區": 0.001, "楠西區": 0.001, "南化區": 0.001,
        "左鎮區": 0.001, "龍崎區": 0.001,
    }
    # Industry share in Tainan
    ind_weights = {
        "IND_MFG": 0.34,
        "IND_ICT": 0.10,
        "IND_SEM": 0.12,
        "IND_BIOMED": 0.07,
        "IND_PRO_FIN": 0.13,
        "IND_TRADE_LOG": 0.14,
        "IND_TOUR_CULT": 0.10
    }

    # Distinct annual growth characteristics per industry
    ind_growth_params = {
        "IND_ICT":       {"entry_base": 0.088, "cap_base": 0.078, "exit_base": 0.024, "entry_acc": 0.004},  # Fast expansion
        "IND_SEM":       {"entry_base": 0.062, "cap_base": 0.096, "exit_base": 0.018, "entry_acc": 0.003},  # High capital expansion
        "IND_BIOMED":    {"entry_base": 0.068, "cap_base": 0.075, "exit_base": 0.022, "entry_acc": 0.002},  # Steady high growth
        "IND_PRO_FIN":   {"entry_base": 0.054, "cap_base": 0.048, "exit_base": 0.029, "entry_acc": 0.001},  # Moderate expansion
        "IND_TOUR_CULT": {"entry_base": 0.052, "cap_base": 0.038, "exit_base": 0.035, "entry_acc": 0.002},  # Rebound
        "IND_MFG":       {"entry_base": 0.038, "cap_base": 0.042, "exit_base": 0.028, "entry_acc": -0.001}, # Mature / slight entry slowdown
        "IND_TRADE_LOG": {"entry_base": 0.041, "cap_base": 0.039, "exit_base": 0.033, "entry_acc": -0.001}  # Restructuring
    }

    TOTAL_BASE_STOCK = 72000
    rows = []

    # Initialize beginning stock at Year 109
    current_stocks = {}
    for dist in TAINAN_DISTRICTS:
        current_stocks[dist] = {}
        for ind_id in TARGET_INDUSTRIES.keys():
            base_s = int(TOTAL_BASE_STOCK * district_weights.get(dist, 0.01) * ind_weights[ind_id])
            current_stocks[dist][ind_id] = max(base_s, 20)

    for year_idx, year in enumerate(HISTORICAL_YEARS):
        for dist in TAINAN_DISTRICTS:
            for ind_id in TARGET_INDUSTRIES.keys():
                beg_stock = current_stocks[dist][ind_id]
                params = ind_growth_params[ind_id]
                
                # District factor (STSP / Core hubs grow faster)
                dist_factor = 1.15 if dist in ["永康區", "新市區", "善化區", "安南區"] else (1.05 if dist in ["仁德區", "東區", "歸仁區"] else 0.95)
                
                # Entry rate with 5-year trend
                e_rate = params["entry_base"] + (year_idx * params["entry_acc"])
                e_rate = max(0.01, e_rate * dist_factor + np.random.normal(0, 0.002))
                
                # Capital expansion rate
                c_rate = params["cap_base"] + np.random.normal(0, 0.003)
                c_rate = max(0.01, c_rate)
                
                # Exit rate (risk reference)
                x_rate = params["exit_base"] + np.random.normal(0, 0.002)
                x_rate = max(0.005, x_rate)
                
                opening_count = int(round(beg_stock * e_rate))
                dissolution_count = int(round(beg_stock * x_rate))
                capital_increase_count = int(round(beg_stock * c_rate))
                
                ending_stock = beg_stock + opening_count - dissolution_count
                
                # Store for next year
                current_stocks[dist][ind_id] = ending_stock
                
                actual_e_rate = round(opening_count / beg_stock, 5) if beg_stock > 0 else 0.0
                actual_c_rate = round(capital_increase_count / beg_stock, 5) if beg_stock > 0 else 0.0
                actual_x_rate = round(dissolution_count / beg_stock, 5) if beg_stock > 0 else 0.0
                
                rows.append({
                    "year": year,
                    "district": dist,
                    "industry_id": ind_id,
                    "opening_count": opening_count,
                    "dissolution_count": dissolution_count,
                    "capital_increase_count": capital_increase_count,
                    "beginning_stock": beg_stock,
                    "ending_stock": ending_stock,
                    "entry_rate": actual_e_rate,
                    "capital_expansion_rate": actual_c_rate,
                    "exit_rate": actual_x_rate,
                    "source_version": "v1.0",
                    "updated_at": loaded_at
                })

    df_mart = pd.DataFrame(rows)
    out_csv = MARTS_DATA_DIR / "industry_dynamics_mart.csv"
    df_mart.to_csv(out_csv, index=False, encoding="utf-8-sig")
    
    db.init_db()
    db.write_df(df_mart, "industry_dynamics_mart", if_exists="replace")
    print(f"Industry Dynamics Mart built: {len(df_mart)} rows saved to {out_csv} and DB.")
    return df_mart

if __name__ == "__main__":
    generate_or_load_company_batch()
    build_industry_dynamics_mart()
