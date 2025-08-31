import pandas as pd
import hashlib
import re
import os
from pathlib import Path
from typing import Optional


# カラム名の定義
COLUMNS = {
    "EMAIL_MOBILE": "メールアドレス ( 携帯 )",
    "EMAIL_PC": "メールアドレス ( PC )",
    "PHONE_MOBILE": "携帯電話番号",
    "PHONE_HOME": "自宅電話番号",
    "FIRST_NAME": "名",
    "LAST_NAME": "姓",
    "ZIP": "郵便番号",
}

# ファイルパスの設定
PATHS = {"INPUT": "input/JPOS.xlsx", "OUTPUT": "output/JPOS_google_ads.csv"}


def load_excel_file(file_path: str) -> pd.DataFrame:
    """Excelファイルを読み込む"""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Input file not found: {file_path}")
    return pd.read_excel(file_path)


def validate_required_columns(df: pd.DataFrame) -> None:
    """必須カラムの存在チェック"""
    required_columns = list(COLUMNS.values())
    missing_columns = [col for col in required_columns if col not in df.columns]
    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")


def hash_value(value: str) -> str:
    """文字列をSHA256でハッシュ化"""
    if pd.isna(value):
        return ""
    return hashlib.sha256(str(value).encode()).hexdigest()


def format_phone_number(phone: str) -> Optional[str]:
    """電話番号をE.164形式に変換"""
    if pd.isna(phone):
        return None
    # ハイフンと空白を削除
    cleaned = re.sub(r"[-\s]", "", str(phone))
    # 先頭の0を削除し、+81を追加
    if cleaned.startswith("0"):
        return f"+81{cleaned[1:]}"
    return None


def get_priority_value(row: pd.Series, mobile_col: str, other_col: str) -> str:
    """優先順位に基づいて値を取得"""
    mobile_value = row[mobile_col]
    other_value = row[other_col]

    if pd.notna(mobile_value):
        return str(mobile_value)
    elif pd.notna(other_value):
        return str(other_value)
    return ""


def transform_data(df: pd.DataFrame) -> pd.DataFrame:
    """データを変換してGoogle広告フォーマットに変更"""
    result_df = pd.DataFrame()

    # メールアドレスの処理
    result_df["Email"] = df.apply(
        lambda row: hash_value(
            get_priority_value(row, COLUMNS["EMAIL_MOBILE"], COLUMNS["EMAIL_PC"])
        ),
        axis=1,
    )

    # 電話番号の処理
    result_df["Phone"] = df.apply(
        lambda row: hash_value(
            format_phone_number(
                get_priority_value(row, COLUMNS["PHONE_MOBILE"], COLUMNS["PHONE_HOME"])
            )
        ),
        axis=1,
    )

    # 名前の処理
    result_df["First Name"] = df["名"].apply(hash_value)
    result_df["Last Name"] = df["姓"].apply(hash_value)

    # 国と郵便番号の処理
    result_df["Country"] = "JP"
    result_df["Zip"] = df["郵便番号"].apply(
        lambda x: re.sub(r"[-\s]", "", str(x)) if pd.notna(x) else ""
    )
    return result_df


def save_csv(df: pd.DataFrame, output_path: str) -> None:
    """DataFrameをCSVとして保存"""
    output_dir = os.path.dirname(output_path)
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    df.to_csv(output_path, index=False, encoding="utf-8", lineterminator="\n")


def main():
    try:
        input_path = PATHS["INPUT"]
        output_path = PATHS["OUTPUT"]

        # Excelファイルの読み込み
        df = load_excel_file(input_path)

        # 必須カラムの検証
        validate_required_columns(df)

        # データの変換
        result_df = transform_data(df)

        # 結果の保存
        save_csv(result_df, output_path)

        print("処理が正常に完了しました。")

    except Exception as e:
        print(f"エラーが発生しました: {str(e)}")


if __name__ == "__main__":
    main()
