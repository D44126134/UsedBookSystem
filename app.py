import streamlit as st
import pandas as pd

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

from database import (
    add_book,
    get_managed_book,
    update_book_status,
    get_books,
    get_books_by_contact,
    update_interested_count
)

from security import hash_password
from matching import search_books
from analytics import calculate_esg_savings, evaluate_pricing_performance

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
    ["首頁", "我要賣書", "我要買書", "管理我的刊登", "後臺模型分析"],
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
        
    st.divider()

    st.subheader("🌱 平台永續循環與效益統計")

    try:
        books_df = get_books()
    except Exception:
        books_df = pd.DataFrame()

    esg = calculate_esg_savings(books_df)

    c1, c2, c3 = st.columns(3)
    c1.metric("平台累計媒合書本數", f"{esg['matched_count']} 本")
    c2.metric("累計為學生節省購書支出", f"NT$ {esg['saved_money_ntd']:,}")
    c3.metric(
        "減少紙張消耗與碳排放量",
        f"{esg['saved_co2_kg']} kg CO₂e",
        delta=f"減少紙張約 {esg['saved_paper_kg']} kg"
    )
    

elif page == "我要賣書":

    st.title("我要賣書")

    st.header("1. 書籍基本資料")

    title = st.text_input("書籍名稱")

    isbn = st.text_input("ISBN（選填）")
    
    author = st.text_input("作者（選填）")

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

    uploaded_photo = st.file_uploader("上傳書籍封面（選填，支援 JPG / PNG）", type=["jpg", "png", "jpeg"])
    image_path = ""

    if uploaded_photo is not None:
        import base64
        import io
        from PIL import Image, ImageOps
        
        img = Image.open(uploaded_photo)
        img = ImageOps.exif_transpose(img)
        img.thumbnail((600, 600))  # 限制圖檔尺寸
        if img.mode != "RGB":
            img = img.convert("RGB")
            
        quality = 75
        while True:
            buffer = io.BytesIO()
            img.save(buffer, format="JPEG", quality=quality, optimize=True)
            base64_str = base64.b64encode(buffer.getvalue()).decode("utf-8")
            temp_path = f"data:image/jpeg;base64,{base64_str}"
            
            if len(temp_path) <= 45000 or quality <= 35:
                image_path = temp_path
                break
            quality -= 10
        
        st.image(img, caption="照片上傳預覽", width=250)

   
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
        "賣家聯絡方式(電話、帳號等，刊登查詢時需輸入)"
    )
    management_password = st.text_input(
        "設定刊登管理密碼(同一帳號請使用相同密碼)",
        type="password",
        help="至少8個字元，未來修改書籍狀態時需要使用"
    )

    confirm_password = st.text_input(
        "再次輸入管理密碼",
        type="password"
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
        elif len(management_password) < 8:
            st.error("管理密碼至少需要8個字元")
        elif management_password != confirm_password:
            st.error("兩次輸入的密碼不一致")
        elif not consent:
            st.error("請確認是否同意公開刊登資料")

        else:

            book = {
                "title": title.strip(),
                "isbn": isbn.strip(),
                "author": author.strip(),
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
                "contact": contact.strip(),
                "defect_details": "、".join(selected_defects),
                "password_hash": hash_password(management_password),
                "image_path": image_path
            }

            try:
                book_id = add_book(book)

                st.success("書籍刊登成功！")

            except Exception:
                st.error("刊登失敗，請檢查資料庫連線。")
                
elif page == "我要買書":
                st.title("我要買書")
                course = st.text_input(
                    "請輸入書名 / 課程名稱 / ISBN / 作者（留空則搜尋全部）",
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


                def get_description(options, score):
                    for description, value in options.items():
                        if value == score:
                            return description
                    return "未提供書況資訊"


                if st.button("搜尋書籍", type="primary"):

                    try:
                        result = search_books(
                            course.strip(), budget, sort_by
                        )

                        st.session_state["search_result"] = result

                    except Exception as e:
                        st.session_state.pop("search_result", None)
                        st.error("搜尋失敗，請檢查資料庫連線。")
                        print("搜尋錯誤類型：", type(e).__name__)

                if "search_result" in st.session_state:

                    result = st.session_state["search_result"]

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
                                    st.write("ISBN：", book["isbn"] if pd.notna(book.get("isbn")) and book["isbn"] else "未提供")
                                    st.write("作者：", book["author"] if pd.notna(book.get("author")) and book["author"] else "未提供")
                                    st.write("版本年份：", book["edition_year"])
                                    st.write("書況等級：", book["condition_grade"])
                                    st.write("書況分數：", book["condition_score"])

                                    img_p = book.get("image_path", "")
                                    if pd.notna(img_p) and str(img_p).strip() != "" and str(img_p) != "None":
                                        try:
                                            st.image(str(img_p), caption="賣家提供書本封面", width=200)
                                        except Exception:
                                            st.caption("圖片載入失敗")
                                    else:
                                        st.caption("賣家未提供實體照片")
                                        
                                    with st.expander("查看完整書況"):

                                        st.write(
                                            "書寫與畫記程度：",
                                            get_description(writing, book["x1"])
                                        )

                                        st.write(
                                            "內頁保存狀況：",
                                            get_description(pages, book["x2"])
                                        )

                                        st.write(
                                            "封面與書脊完整度：",
                                            get_description(cover, book["x3"])
                                        )

                                        st.write(
                                            "氣味與附加配件：",
                                            get_description(accessories, book["x4"])
                                        )

                                        st.write(
                                            "重大瑕疵扣分：",
                                            book["penalty"]
                                        )

                                        details = book.get("defect_details", "")

                                        if pd.notna(details) and details:
                                            st.warning(str(details))

                                        elif book["penalty"] == 0:
                                            st.success("無申報重大瑕疵")

                                        else:
                                            st.warning("未記錄具體瑕疵內容")

                                    st.write("聯絡方式：", book["contact"])

                                    created_at = book.get("created_at", "")

                                    if pd.notna(created_at) and created_at:
                                        st.caption(f"刊登日期：{created_at}")

                                with col2:

                                    original = book["original_price"]
                                    asking = book["asking_price"]

                                    st.metric(
                                        "售價",
                                        f"NT$ {asking:.0f}"
                                    )

                                    st.caption(
                                        f"原價：NT$ {original:.0f}"
                                    )

                                    if original > 0:

                                        discount_rate = asking / original * 10
                                        saving = original - asking

                                        st.write(f"原價 {discount_rate:.1f} 折")

                                        if saving > 0:
                                            st.success(f"節省 NT$ {saving:.0f}")

                                        elif saving == 0:
                                            st.caption("與原價相同")

                                        else:
                                            st.warning("售價高於原價")


                                    interested_cnt = int(book.get("interested_count", 0)) if pd.notna(book.get("interested_count")) else 0
                    
                                    if "wanted_books" not in st.session_state:
                                        st.session_state["wanted_books"] = set()

                                    book_id = str(book["book_id"])
                                    interested_cnt = int(book.get("interested_count", 0)) if pd.notna(book.get("interested_count")) else 0
                                    is_wanted = book_id in st.session_state["wanted_books"]

                                    btn_label = f"取消想要 ({interested_cnt})" if is_wanted else f"想要這本書 ({interested_cnt})"
                                    btn_type = "secondary" if is_wanted else "primary"

                                    if st.button(btn_label, key=f"want_{book_id}", type=btn_type, use_container_width=True):
                                        delta = -1 if is_wanted else 1
                                        new_count = update_interested_count(book_id, delta=delta)

                                        if is_wanted:
                                            st.session_state["wanted_books"].discard(book_id)
                                            st.toast("已取消購買意願", icon="↩️")
                                        else:
                                            st.session_state["wanted_books"].add(book_id)
                                            st.toast("已為您向賣家表達購買意願！", icon="🎉")

                                        if "search_result" in st.session_state:
                                            st.session_state["search_result"].loc[
                                                st.session_state["search_result"]["book_id"] == book["book_id"],
                                                "interested_count"
                                            ] = new_count

                                        st.rerun()


elif page == "管理我的刊登":
    st.title("管理我的刊登")
    st.write("輸入您刊登時填寫的聯絡方式與管理密碼，即可一次檢視與管理您上架的所有書籍。")

    col1, col2 = st.columns(2)
    with col1:
        seller_contact = st.text_input("賣家聯絡方式", placeholder="例如：0912345678")
    with col2:
        manage_password = st.text_input("管理密碼", type="password")

    if st.button("查詢我的所有刊登", type="primary"):
        if not seller_contact.strip() or not manage_password:
            st.error("請輸入聯絡方式與管理密碼！")
        else:
            try:
                my_books = get_books_by_contact(seller_contact.strip(), manage_password)
                if my_books is None or my_books.empty:
                    st.error("查無刊登紀錄，或密碼輸入錯誤！")
                else:
                    st.session_state["my_books"] = my_books
            except Exception as e:
                st.error("查詢失敗，請檢查資料庫連線。")

    # 展示查詢結果與單本狀態更新按鈕
    if "my_books" in st.session_state:
        df_my = st.session_state["my_books"]

        active_count = len(df_my[df_my["status"] == "available"])
        sold_count = len(df_my[df_my["status"] == "sold"])

        st.divider()
        st.markdown(f"### 📊 刊登統計：共 **{len(df_my)}** 本（販售中 **{active_count}** 本 / 已售出 **{sold_count}** 本）")

        for idx, book in df_my.iterrows():
            with st.container(border=True):
                c1, c2, c3 = st.columns(3)
                with c1:
                    st.subheader(book["title"])
                    st.caption(f"課程：{book['course']}")
                with c2:
                    st.metric("售價", f"NT$ {book['asking_price']}")
                    want_count = int(book.get("interested_count", 0)) if pd.notna(book.get("interested_count")) else 0
                    st.metric("購買意願", f"❤️ {want_count} 人想要")
                    status_map = {"available": "🟢 販售中", "sold": "🔴 已售出", "removed": "⚪ 已下架"}
                    st.write(f"狀態：{status_map.get(book['status'], book['status'])}")
                with c3:
                    status_options = ["🟢 販售中", "🔴 已售出", "⚪ 已下架"]
                    status_code_map = {"🟢 販售中": "available", "🔴 已售出": "sold", "⚪ 已下架": "removed"}
                    status_map = {"available": "🟢 販售中", "sold": "🔴 已售出", "removed": "⚪ 已下架"}

                    current_label = status_map.get(book["status"], "🟢 販售中")
                    current_index = status_options.index(current_label) if current_label in status_options else 0

                    selected_label = st.selectbox(
                        "變更狀態",
                        options=status_options,
                        index=current_index,
                        key=f"select_{book['book_id']}"
                    )

                    selected_code = status_code_map[selected_label]

                    if selected_code != book["status"]:
                        if st.button("確認修改", key=f"btn_{book['book_id']}"):
                            if update_book_status(book["book_id"], selected_code):
                                st.success(f"《{book['title']}》狀態已更新為「{selected_label}」！")
                                st.session_state.pop("my_books", None)
                                st.rerun()
                            else:
                                st.error("修改失敗！")

                

elif page == "後臺模型分析":
    st.title("智慧估價模型成效分析")
    st.caption("即時監控 Scikit-learn 線性回歸模型之擬合狀況與誤差指標 (MAE / RMSE)")

    admin_pwd = st.text_input("請輸入管理者金鑰", type="password")
    
    if admin_pwd == "12345":
        st.success("驗證成功")
        import plotly.express as px
        import plotly.graph_objects as go

        res = evaluate_pricing_performance()
        if res and res["sample_count"] > 0:
            st.markdown("### 📊 模型核心成效指標 (Key Metrics)")
            col1, col2, col3 = st.columns(3)
            col1.metric("測試樣本數", f"{res['sample_count']} 筆")
            col2.metric("平均絕對誤差 (MAE)", f"{res['mae']} 元", help="反映日常平均偏差金額")
            col3.metric("均方根誤差 (RMSE)", f"{res['rmse']} 元", help="反映對極端開價的敏感度")

            st.markdown("---")
            st.markdown("### 📈 估價模型擬合散佈圖 (Actual vs. Predicted)")

            df = get_books()
            if df is not None and not df.empty:
                for col in ["asking_price", "min_price", "max_price"]:
                    if col in df.columns:
                        df[col] = pd.to_numeric(df[col], errors="coerce")
                
                valid = df.dropna(subset=["asking_price", "min_price", "max_price"])
                valid = valid[valid["asking_price"] > 0].copy()

                if not valid.empty:
                    valid["pred_price"] = (valid["min_price"] + valid["max_price"]) / 2.0

                    fig = px.scatter(
                        valid,
                        x="asking_price",
                        y="pred_price",
                        labels={
                            "asking_price": "賣家真實開價 (NT$)",
                            "pred_price": "系統估價中值 (NT$)"
                        },
                        title="真實開價 vs 系統模型估價擬合圖"
                    )

                    max_p = max(valid["asking_price"].max(), valid["pred_price"].max())
                    fig.add_trace(
                        go.Scatter(
                            x=[0, max_p],
                            y=[0, max_p],
                            mode="lines",
                            name="理想無誤差線 (y=x)",
                            line=dict(color="red", dash="dash")
                        )
                    )

                    st.plotly_chart(fig, use_container_width=True)
                    
            perf = evaluate_pricing_performance(df)
            if perf and perf["sample_count"] > 0:
                c1, c2, c3 = st.columns(3)
                c1.metric("有效評估樣本數", f"{perf['sample_count']} 本")
                c2.metric("平均絕對誤差 (MAE)", f"NT$ {perf['mae']}")
                c3.metric("均方根誤差 (RMSE)", f"NT$ {perf['rmse']}")
            else:
                st.info("目前尚無足夠的有效樣本可計算 MAE 與 RMSE。")
                
        else:
            st.info("💡 目前資料庫尚未累積足夠刊登書籍，請先新增書籍以產生統計圖表。")
            
    elif admin_pwd != "":
        st.error("❌ 密碼錯誤，請重新輸入！")
    else:
        st.warning("🔒 請輸入管理者密碼（預設：12345）以檢視模型分析儀表板。")
