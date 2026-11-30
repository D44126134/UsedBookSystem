from database import get_books
import pandas as pd
def search_books(course, budget, sort_by):

    df = get_books()

    # 課程名稱篩選
    df = df[df["course"].str.contains(
        course,
        case=False,
        na=False,
        regex=False
    )]

    # 預算篩選
    df = df[df["asking_price"] <= budget]

    # 只顯示尚未售出的書籍
    df = df[df["status"] == "available"]

    # 排序
    if sort_by == "price_low":
        df = df.sort_values(
            "asking_price", ascending=True
        )

    elif sort_by == "price_high":
        df = df.sort_values(
            "asking_price", ascending=False
        )

    elif sort_by == "condition":
        df = df.sort_values(
            "condition_score", ascending=False
        )

    return df

if __name__ == "__main__":

    course = input("請輸入課程名稱：")

    budget = float(input("請輸入預算上限："))

    print("1. 價格由低到高")
    print("2. 價格由高到低")
    print("3. 書況由好到差")

    choice = input("請選擇排序方式：")

    if choice == "1":
        sort_by = "price_low"

    elif choice == "2":
        sort_by = "price_high"

    else:
        sort_by = "condition"

    result = search_books(
        course, budget, sort_by
    )

    if result.empty:
        print("找不到符合條件的書籍")

    else:
        print(result[[
            "title",
            "course",
            "condition_score",
            "condition_grade",
            "asking_price",
            "contact"
        ]].to_string(index=False))

def search_and_match_books(df: pd.DataFrame, course_or_dept: str, max_budget: float) -> pd.DataFrame:
    """
    買家條件篩選：過濾課名/系所與預算，並排除已售出書籍
    """
    # 僅搜尋上架中 (Available) 的二手書
    available_df = df[df['status'] == 'Available'].copy()
    
    # 進行不分大小寫的模糊比對
    mask = (
        available_df['course_name'].str.contains(course_or_dept, case=False, na=False) |
        available_df['department'].str.contains(course_or_dept, case=False, na=False)
    )
    
    # 滿足關鍵字與預算條件
    matched_df = available_df[mask & (available_df['price'] <= max_budget)]
    
    # 依價格由低到高、書況由好到壞排序
    return matched_df.sort_values(by=['price', 'condition_score'], ascending=[True, False])

def calculate_esg_savings(matched_books: pd.DataFrame, avg_book_weight_kg: float = 0.8) -> dict:
    """
    ESG 效益統計：計算平均節省金額與碳排放減少量 (kgCO2)
    說明：每公斤全新書籍印刷約產生 1.2 kgCO2 碳排放
    """
    total_count = len(matched_books)
    if total_count == 0:
        return {"matched_count": 0, "saved_money": 0, "saved_co2_kg": 0.0}
    
    # 節省金額 = 原價 - 二手價
    saved_money = (matched_books['original_price'] - matched_books['price']).sum()
    
    # 減碳量換算
    saved_co2_kg = total_count * avg_book_weight_kg * 1.2
    
    return {
        "matched_count": total_count,
        "saved_money_ntd": round(saved_money),
        "saved_co2_kg": round(saved_co2_kg, 2)
    }
