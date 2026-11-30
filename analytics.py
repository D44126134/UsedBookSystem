import pandas as pd

def calculate_esg_savings(
    df: pd.DataFrame,
    avg_book_weight_kg: float = 0.8,  # 單本教科書平均重量（公斤）
    co2_factor: float = 1.2            # 單位重量減碳換算係數（kg CO2e / kg）
):
    """
    計算
    1. 平台累計媒合書本數
    2. 累計為學生節省購書支出
    3. 減少紙張消耗與碳排放量
    """
    #若資料庫為空或無法讀取，直接回傳 0
    if df is None or df.empty:
        return {
            "matched_count": 0,
            "saved_money_ntd": 0,
            "saved_paper_kg": 0.0,
            "saved_co2_kg": 0.0
        }

    work_df = df.copy()

    # 若資料庫已有標記「已售出 (sold)」的書籍，優先以已售出本數統計；
    # 若目前尚無已售出紀錄，則以全站現有刊登書籍統計
    if "status" in work_df.columns and (work_df["status"] == "sold").any():
        target_df = work_df[work_df["status"] == "sold"]
    else:
        target_df = work_df

    # 將原價與售價安全轉為數值（空值或異常值補 0）
    orig = pd.to_numeric(target_df.get("original_price", 0), errors="coerce").fillna(0)
    price = pd.to_numeric(target_df.get("asking_price", 0), errors="coerce").fillna(0)

    # 1. 平台累計媒合書本數
    matched_count = len(target_df)

    # 2. 累計為學生節省購書支出（原價 - 二手售價，最低為 0）
    saved_money = (orig - price).clip(lower=0).sum()

    # 3. 減少紙張消耗與碳排放量
    saved_paper_kg = matched_count * avg_book_weight_kg
    saved_co2_kg = saved_paper_kg * co2_factor

    return {
        "matched_count": int(matched_count),
        "saved_money_ntd": int(round(saved_money)),
        "saved_paper_kg": round(float(saved_paper_kg), 1),
        "saved_co2_kg": round(float(saved_co2_kg), 2)
    }
