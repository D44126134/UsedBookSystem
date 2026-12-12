import streamlit as st
from datetime import datetime
from zoneinfo import ZoneInfo
from security import verify_password
import gspread
import pandas as pd
from pathlib import Path
from uuid import uuid4
def connect_database():

    credential_path = (
        Path(__file__).parent / "credentials.json"
    )

    if credential_path.exists():

        gc = gspread.service_account(
            filename=str(credential_path)
        )

    else:

        gc = gspread.service_account_from_dict(
            dict(st.secrets["gcp_service_account"])
        )

    spreadsheet = gc.open_by_key(
        "12r6WeRf_Ktg1a7JYiBGs568fDf1UE_ElAji8csQGIUU"
    )

    worksheet = spreadsheet.worksheet("books")

    return worksheet
columns = [
    "book_id",
    "title",
    "isbn",
    "author",
    "course",
    "edition_year",
    "original_price",
    "x1",
    "x2",
    "x3",
    "x4",
    "penalty",
    "condition_score",
    "condition_grade",
    "min_price",
    "max_price",
    "asking_price",
    "contact",
    "status",
    "defect_details",
    "created_at",
    "password_hash",
    "image_path",
    "interested_count"
]
def get_books():

    worksheet = connect_database()

    records = worksheet.get_all_records(
        numericise_ignore=["all"]
    )

    df = pd.DataFrame(records, columns=columns)

    numeric_columns = [
        "edition_year", "original_price",
        "x1", "x2", "x3", "x4", "penalty",
        "condition_score", "min_price",
        "max_price", "asking_price",
        "interested_count"
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        )

    return  df.drop(columns=["password_hash"], errors="ignore")

def add_book(book):

    worksheet = connect_database()

    book["book_id"] = str(uuid4())
    book["status"] = "available"
    book["interested_count"] = 0

    book["created_at"] = datetime.now(
        ZoneInfo("Asia/Taipei")
    ).strftime("%Y-%m-%d %H:%M:%S")

    row = []

    for col in columns:
        row.append(book.get(col, ""))

    worksheet.append_row(
        row,
        value_input_option="RAW"
    )

    return book["book_id"]

def authenticate_book(book_id, password):

    worksheet = connect_database()

    records = worksheet.get_all_records(
        numericise_ignore=["all"]
    )

    for row_number, book in enumerate(
        records, start=2
    ):

        if str(book["book_id"]) == book_id:

            if verify_password(
                password,
                str(book["password_hash"])
            ):

                return worksheet, row_number, book

            return None

    return None

def get_managed_book(book_id, password):

    result = authenticate_book(
        book_id, password
    )

    if result is None:
        return None

    worksheet, row_number, book = result

    book.pop("password_hash", None)

    return book

def update_book_status(book_id, new_status):

    if new_status not in ["available", "sold", "removed"]:
        return False

    worksheet = connect_database()
    records = worksheet.get_all_records(numericise_ignore=["all"])

    for row_number, book in enumerate(records, start=2):
        if str(book.get("book_id", "")) == str(book_id):
            header = worksheet.row_values(1)
            if "status" not in header:
                return False
            status_column = header.index("status") + 1
            worksheet.update_cell(row_number, status_column, new_status)
            return True
    return False

def get_books_by_contact(contact_info, password):
    worksheet = connect_database()
    records = worksheet.get_all_records(numericise_ignore=["all"])
    seller_books = []

    for book in records:
        if str(book.get("contact", "")).strip() == str(contact_info).strip():
            if verify_password(password, str(book.get("password_hash", ""))):
                book_data = book.copy()
                book_data.pop("password_hash", None)
                seller_books.append(book_data)

    return pd.DataFrame(seller_books) if seller_books else None

def update_interested_count(book_id, delta=1):
    worksheet = connect_database()
    records = worksheet.get_all_records(numericise_ignore=["all"])

    for row_number, book in enumerate(records, start=2):
        if str(book.get("book_id", "")) == str(book_id):
            current_val = pd.to_numeric(book.get("interested_count", 0), errors="coerce")
            current_count = 0 if pd.isna(current_val) else int(current_val)
            new_count = max(0, current_count + delta) 

            header = worksheet.row_values(1)
            col_idx = header.index("interested_count") + 1 if "interested_count" in header else len(header)
            worksheet.update_cell(row_number, col_idx, new_count)
            return new_count

    return 0
