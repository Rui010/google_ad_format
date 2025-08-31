# Google広告顧客データ変換ツール

## 概要
Excelファイルの顧客データをGoogle広告のカスタマーマッチング用フォーマットに変換するツールです。

## 必要要件
- Python 3.8以上
- pandas
- openpyxl

## インストール
```bash
pip install pandas openpyxl
```

## 使用方法
1. `input`フォルダを作成し、変換したいExcelファイルを`JPOS.xlsx`として配置
2. 以下のコマンドを実行
```bash
python main.py
```
3. 変換されたCSVファイルが`output`フォルダに生成されます

## ファイル形式
### 入力ファイル（Excel）
必須カラム：
- メールアドレス(携帯)
- メールアドレス(PC)
- 携帯電話番号
- 自宅電話番号
- 名
- 姓
- 郵便番号

### 出力ファイル（CSV）
- Email（ハッシュ化）
- Phone（E.164形式でハッシュ化）
- First Name（ハッシュ化）
- Last Name（ハッシュ化）
- Country（JP固定）
- Zip（ハイフンなし）