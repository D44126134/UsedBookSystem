discount = {
    "S": (0.80, 1.00),
    "A": (0.65, 0.85),
    "B": (0.50, 0.70),
    "C": (0.30, 0.60),
    "D": (0.00, 0.35)
}

def calculate_price(original_price, grade, edition_year=2024, score=100, penalty=0):
    # 1. 優先嘗試呼叫 analytics.py 的線性回歸模型
    try:
        from database import get_books
        from analytics import train_linear_pricing_model, predict_price_lr
        
        df = get_books()
        model, mae = train_linear_pricing_model(df)
        
        if model is not None:
            _, min_price, max_price = predict_price_lr(
                model, mae, original_price, edition_year, score, penalty
            )
            return min_price, max_price
    except Exception as e:
        print("機器學習估價暫未啟用，切換至規則字典：", e)

    # 2.若資料不夠訓練，自動退到等級折價
    low, high = discount.get(grade, (0.50, 0.70))
    min_price = round(original_price * low)
    max_price = round(original_price * high)
    
    return min_price, max_price


if __name__ == "__main__":

    from book_condition import calculate_score
    from book_condition import get_grade
    from book_condition import calculate_penalty

    original_price = 1000

    x1 = 85
    x2 = 85
    x3 = 100
    x4 = 100

    selected_defects = []

    penalty = calculate_penalty(selected_defects)

    score = calculate_score(x1, x2, x3, x4, penalty)

    grade = get_grade(score)

    min_price, max_price = calculate_price(
        original_price, grade
    )

    print("書籍原價：", original_price)
    print("書況分數：", score)
    print("書況等級：", grade)
    print(f"建議售價：{min_price} ~ {max_price} 元")
