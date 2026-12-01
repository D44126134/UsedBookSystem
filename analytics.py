import numpy as np
import pandas as pd

def calculate_esg_savings(
    df: pd.DataFrame,
    avg_book_weight_kg: float = 0.8,  # 單本教科書平均重量（公斤）
    co2_factor: float = 1.2            # 單位重量減碳換算係數（kg CO2e / kg）
):
    """
    統計狀態為已售出的書籍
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
     if "status" in work_df.columns:
        target_df = work_df[work_df["status"] == "sold"]
    else:
        target_df = pd.DataFrame()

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

# ==========================================
# 2. 估價模型成效評估 (MAE & RMSE)
# ==========================================
def evaluate_pricing_performance(df: pd.DataFrame = None):
    """
    自動計算估價模型與賣家真實開價間之 MAE 與 RMSE 評估指標
    """
    if df is None:
        try:
            from database import get_books
            df = get_books()
        except Exception as e:
            print("❌ 無法讀取資料庫：", e)
            return None

    if df is None or df.empty:
        return {"sample_count": 0, "mae": 0.0, "rmse": 0.0}

    work_df = df.copy()
    required_cols = ["asking_price", "min_price", "max_price"]
    for col in required_cols:
        if col in work_df.columns:
            work_df[col] = pd.to_numeric(work_df[col], errors="coerce")

    valid_df = work_df.dropna(subset=required_cols)
    valid_df = valid_df[(valid_df["asking_price"] > 0) & (valid_df["max_price"] > 0)].copy()

    if valid_df.empty:
        return {"sample_count": 0, "mae": 0.0, "rmse": 0.0}

    y_true = valid_df["asking_price"]
    y_pred = (valid_df["min_price"] + valid_df["max_price"]) / 2.0

    mae = (y_true - y_pred).abs().mean()
    rmse = np.sqrt(((y_true - y_pred) ** 2).mean())

    return {
        "sample_count": int(len(valid_df)),
        "mae": round(float(mae), 2),
        "rmse": round(float(rmse), 2)
    }


#線性回歸擬合與估價 (Scikit-learn OLS)
def train_linear_pricing_model(df: pd.DataFrame):
    """
    使用歷史書籍數據訓練 Scikit-learn 線性回歸模型 (最小平方法 OLS)
    """
    try:
        from sklearn.linear_model import LinearRegression
        from sklearn.metrics import mean_absolute_error
    except ImportError:
        return None, None
        
    feature_cols = ["original_price", "edition_year", "condition_score", "penalty"]
    
    if df is None or df.empty:
        return None, None

    work_df = df.copy()
    
    for col in feature_cols + ["asking_price"]:
        if col in work_df.columns:
            work_df[col] = pd.to_numeric(work_df[col], errors="coerce")
            
    valid_df = work_df.dropna(subset=feature_cols + ["asking_price"])
    valid_df = valid_df[valid_df["asking_price"] > 0].copy()
    
    # 歷史有效資料少於 5 筆時，回傳 None
    if len(valid_df) < 5:
        return None, None
        
    X = valid_df[feature_cols]
    y = valid_df["asking_price"]
    
    model = LinearRegression()
    model.fit(X, y)
    
    y_pred = model.predict(X)
    mae = mean_absolute_error(y, y_pred)
    
    return model, mae

def predict_price_lr(model, mae, original_price, edition_year, condition_score, penalty):
    """
    使用訓練好的線性回歸模型預測建議售價與合理價格區間 (預測中值 ± MAE)
    """
    input_data = pd.DataFrame([{
        "original_price": original_price,
        "edition_year": edition_year,
        "condition_score": condition_score,
        "penalty": penalty
    }])
    
    pred_price = model.predict(input_data)[0]
    pred_price = max(10, min(pred_price, original_price))
    
    buffer = max(20, round(mae)) if mae else 30
    min_price = max(10, round(pred_price - buffer))
    max_price = min(original_price, round(pred_price + buffer))
    
    return round(pred_price), min_price, max_price
