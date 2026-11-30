import streamlit as st

from book_condition import (
    writing,
    pages,
    cover,
    accessories,
    defects,
    calculate_penalty,
    calculate_score,
    get_grade
)

from pricing import calculate_price
from database import add_book
from matching import search_books

st.set_page_config(
    page_title="成大二手書智慧媒合系統",
    page_icon="📚",
    layout="wide"
)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;600;700&family=Noto+Serif+TC:wght@400;600;700;900&display=swap');

    html, body, .stApp {
    font-family: 'Noto Sans TC', sans-serif;
}
    .block-container {
        max-width: 1200px;
        padding-top: 3rem;
        padding-bottom: 3rem;
    }

    h1 {
    font-family: 'Noto Serif TC', serif !important;
    font-size: 42px !important;
    font-weight: 900;
    color: #162D46;
    letter-spacing: 2px;
    }

    h2 {
    font-family: 'Noto Serif TC', serif !important;
    font-weight: 700;
    color: #285879;
    }

    h3, p, label, input, button {
    font-family: 'Noto Sans TC', sans-serif !important;
    }
    div.stButton > button {
        border-radius: 10px;
        min-height: 45px;
        font-weight: 600;
    }

    div[data-testid="stMetric"] {
        background-color: white;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #E0E6ED;
    }

    div[data-testid="stMetricValue"] {
        color: #285879;
    }

</style>
""", unsafe_allow_html=True)
def change_page(new_page):
    st.session_state["page"] = new_page


st.sidebar.title("功能選單")

page = st.sidebar.radio(
    "請選擇功能",
    ["首頁", "我要賣書", "我要買書"],
    key="page"
)
if page == "首頁":

    st.title("📚 成大二手書智慧媒合系統")

    st.write(
        "透過標準化書況評估、合理估價與條件搜尋，"
        "提升二手書交易效率。"
    )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        st.header("我要賣書")

        st.write("1. 輸入書籍基本資料")
        st.write("2. 填寫書況評估問卷")
        st.write("3. 取得建議售價")
        st.write("4. 確認售價並刊登")

        st.button(
            "開始賣書 →",
            on_click=change_page,
            args=("我要賣書",),
            type="primary",
            use_container_width=True
        )

    with col2:

        st.header("我要買書")

        st.write("1. 輸入課程名稱")
        st.write("2. 設定預算上限")
        st.write("3. 比較書況與價格")
        st.write("4. 聯絡賣家")

        st.button(
            "開始找書 →",
            on_click=change_page,
            args=("我要買書",),
            type="primary",
            use_container_width=True
        )

elif page == "我要賣書":

    st.title("我要賣書")

    st.header("1. 書籍基本資料")

    title = st.text_input("書籍名稱")

    isbn = st.text_input("ISBN（選填）")

    course = st.text_input("適用課程名稱")

    edition_year = st.number_input(
        "版本年份",
        min_value=1900,
        max_value=2026,
        value=2024,
        step=1
    )

    original_price = st.number_input(
        "書籍原價（元）",
        min_value=1,
        value=500,
        step=1
    )
    st.divider()

    st.header("2. 書況評估")

    writing_choice = st.radio(
        "書寫與畫記程度（40%）",
        list(writing.keys())
    )

    pages_choice = st.radio(
        "內頁保存狀況（25%）",
        list(pages.keys())
    )

    cover_choice = st.radio(
        "封面與書脊完整度（25%）",
        list(cover.keys())
    )

    accessories_choice = st.radio(
        "氣味與附加配件（10%）",
        list(accessories.keys())
    )

    selected_defects = st.multiselect(
        "重大瑕疵（可複選）",
        list(defects.keys())
    )

    x1 = writing[writing_choice]
    x2 = pages[pages_choice]
    x3 = cover[cover_choice]
    x4 = accessories[accessories_choice]

    penalty = calculate_penalty(selected_defects)

    score = calculate_score(
        x1, x2, x3, x4, penalty
    )

    grade = get_grade(score)

    min_price, max_price = calculate_price(
        original_price, grade
    )

    st.divider()

    st.header("3. 書況評估與估價結果")

    col1, col2, col3 = st.columns(3)

    col1.metric("書況總分", f"{score:.2f}")

    col2.metric("書況等級", grade)

    col3.metric("重大瑕疵扣分", penalty)

    st.progress(score / 100)

    st.subheader(
        f"建議售價：NT$ {min_price} ～ {max_price}"
    )
    st.divider()

    st.header("4. 確認售價與刊登")

    asking_price = st.number_input(
        "你的實際售價（元）",
        min_value=0,
        value=None,
        step=1
    )

    contact = st.text_input(
        "賣家聯絡方式"
    )

    consent = st.checkbox(
        "我同意將書籍資料及聯絡方式公開給網站使用者"
    )

    if st.button("確認刊登", type="primary"):

        if not title.strip():
            st.error("請輸入書籍名稱")

        elif not course.strip():
            st.error("請輸入課程名稱")

        elif asking_price is None:
            st.error("請輸入實際售價")

        elif not contact.strip():
            st.error("請輸入聯絡方式")

        elif not consent:
            st.error("請確認是否同意公開刊登資料")

        else:

            book = {
                "title": title.strip(),
                "isbn": isbn.strip(),
                "course": course.strip(),
                "edition_year": edition_year,
                "original_price": original_price,
                "x1": x1,
                "x2": x2,
                "x3": x3,
                "x4": x4,
                "penalty": penalty,
                "condition_score": score,
                "condition_grade": grade,
                "min_price": min_price,
                "max_price": max_price,
                "asking_price": asking_price,
                "contact": contact.strip()
            }

            try:
                book_id = add_book(book)

                st.success("書籍刊登成功！")

                st.write("書籍編號：", book_id)

            except Exception:
                st.error("刊登失敗，請檢查資料庫連線。")
elif page == "我要買書":

    st.title("我要買書")

    course = st.text_input(
        "課程名稱",
        placeholder="例如：統計學"
    )

    budget = st.number_input(
        "預算上限（元）",
        min_value=0,
        value=1000,
        step=50
    )

    sort_options = {
        "價格由低到高": "price_low",
        "價格由高到低": "price_high",
        "書況由好到差": "condition"
    }

    sort_choice = st.selectbox(
        "排序方式",
        list(sort_options.keys())
    )

    sort_by = sort_options[sort_choice]
    if st.button("搜尋書籍", type="primary"):

        try:
            result = search_books(
                course.strip(), budget, sort_by
            )

            st.divider()

            st.subheader(
                f"搜尋結果：共 {len(result)} 本書籍"
            )

            if result.empty:
                st.warning("找不到符合條件的書籍")

            else:
                for index, book in result.iterrows():

                    with st.container(border=True):

                        col1, col2 = st.columns([3, 1])

                        with col1:

                            st.subheader(str(book["title"]))

                            st.write("適用課程：", book["course"])

                            st.write("ISBN：", book["isbn"])

                            st.write("版本年份：", book["edition_year"])

                            st.write("書況等級：", book["condition_grade"])

                            st.write("書況分數：", book["condition_score"])

                            st.write("聯絡方式：", book["contact"])

                        with col2:

                            st.metric(
                                "售價",
                                f'NT$ {book["asking_price"]:.0f}'
                            )

                            st.caption(
                                f'原價：{book["original_price"]:.0f} 元'
                            )

        except Exception as e:
            st.error("搜尋失敗，請檢查資料庫連線。")
            print(e)