from database import get_books
import pandas as pd
def search_books(course, budget, sort_by):

    df = get_books()

    # 課程名稱篩選
    if course and str(course).strip():
        raw_kw = str(course).strip()
        kw = raw_kw.replace("學", "")
        kw_isbn = raw_kw.replace("-", "")

        match_title = df["title"].fillna("").astype(str).str.contains(kw, case=False, regex=False)
        match_course = df["course"].fillna("").astype(str).str.contains(kw, case=False, regex=False)
        match_isbn = (
            df["isbn"].fillna("").astype(str).str.replace("-", "", regex=False)
            .str.contains(kw_isbn, case=False, regex=False)
            if "isbn" in df.columns else pd.Series(False, index=df.index)
        )
        match_author = (
            df["author"].fillna("").astype(str).str.contains(raw_kw, case=False, regex=False)
            if "author" in df.columns else pd.Series(False, index=df.index)
        )

        df = df[match_title | match_course | match_isbn | match_author]
         
    # 預算篩選
    if budget is not None:
        asking_num = pd.to_numeric(
            df["asking_price"], errors="coerce"
        )
        df = df[
            (asking_num >= 0) &
            (asking_num <= budget)
        ]

    # 只顯示尚未售出的書籍
    df = df[df["status"].astype(str).str.strip().str.lower() == "available"]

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
