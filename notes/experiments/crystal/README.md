# 再現手順
report.md に定理・証明・先行研究・未決事項を記した．作業用コピーを展開して以下を実行する．検査には Python 3 の標準ライブラリだけを使う．
```sh
sha256sum -c SHA256SUMS
python3 -I -O audit.py | diff audit.jsonl -
python3 -I -O transfer.py | diff transfer.jsonl -
python3 layers.py | diff layers.jsonl -
python3 rectangle.py | diff rectangle.jsonl -
python3 -I -O hooks.py | diff hooks.jsonl -
```
layers.py の lifted(x,cols) が元座標の点を通る鎖を返す．cert/ の一列形，col11/，col13/ が原予想への転送に必要な全証明書．cert/ の他の形は結晶辺に制限した別実験．各JSONの paths は鎖→頂点→文字の順で，一列形の各頂点は粒子位置を降順に並べている．binary8.json は従来の armstrong_ribbons_followup.zip の cert/a8.json をそのまま再使用した．
探索をやり直す場合は search.py，columns.py，batch.py を別の空ディレクトリにコピーして実行する．Linux の Z3 共有ライブラリ libz3.so.4 が必要（ctypes 経由）．
```sh
python3 batch.py
python3 columns.py 11 30
python3 columns.py 13 55
```
正解は一意でなく，時間上限は機種依存．同梱ログは形・鎖数・実測秒数を記録する．実行環境は environment.txt．乱数種は探索23，原領域の抽出20261130．
