import pandas as pd

def calculate_esg_savings(
    df: pd.DataFrame,
    avg_book_weight_kg: float = 0.8,  # 單本教科書平均重量（公斤）
    co2_factor: float = 1.2            # 單位重量減碳換算係數（kg CO2e / kg）
):
    """
    只統計狀態為已售出（status == "sold"）的書籍，計算三項核心效益指標：
    1. 平台累計媒合書本數
    2. 累計為學生節省購書支出
    3. 減少紙張消耗與碳排放量
    """
    if df is None or df.empty or "status" not in df.columns:
        return {
            "matched_count": 0,
            "saved_money_ntd": 0,
            "saved_paper_kg": 0.0,
            "saved_co2_kg": 0.0
        }

    # 只篩選出已售出（sold）的書籍
    sold_df = df[df["status"].astype(str).str.strip() == "sold"]

    if sold_df.empty:
        return {
            "matched_count": 0,
            "saved_money_ntd": 0,
            "saved_paper_kg": 0.0,
            "saved_co2_kg": 0.0
        }

    orig = pd.to_numeric(sold_df.get("original_price", 0), errors="coerce").fillna(0)
    price = pd.to_numeric(sold_df.get("asking_price", 0), errors="coerce").fillna(0)

    matched_count = len(sold_df)
    saved_money = (orig - price).clip(lower=0).sum()
    saved_paper_kg = matched_count * avg_book_weight_kg
    saved_co2_kg = saved_paper_kg * co2_factor

    return {
        "matched_count": int(matched_count),
        "saved_money_ntd": int(round(saved_money)),
        "saved_paper_kg": round(float(saved_paper_kg), 1),
        "saved_co2_kg": round(float(saved_co2_kg), 2)
    }
