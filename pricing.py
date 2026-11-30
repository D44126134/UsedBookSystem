discount = {
    "S": (0.80, 1.00),
    "A": (0.65, 0.85),
    "B": (0.50, 0.70),
    "C": (0.30, 0.60),
    "D": (0.00, 0.35)
}
def calculate_price(original_price, grade):

    low, high = discount[grade]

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