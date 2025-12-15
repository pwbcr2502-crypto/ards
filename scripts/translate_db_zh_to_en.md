# Translate DB Chinese → English

该脚本用于把数据库里“包含中文字符”的字段导出到 CSV，然后你把 CSV 里的 `translation` 列补全为英文，再回填到数据库。

强烈建议在回填前先备份数据库（例如导出 SQL 或做快照）。

## 1) 导出（默认只扫业务表/字段，避免误伤 SQL、密码、日志等）

```bash
python scripts/translate_db_zh_to_en.py extract --out translations.csv
```

如果你的 `.env` 在 `backend/.env`，脚本会自动读取；否则请通过环境变量或 `--database-url` 提供数据库连接。

## 2) 翻译

打开 `translations.csv`，把每一行的 `translation` 填成英文（保留模板变量/占位符原样）。

## 3) 回填（默认不提交）

```bash
python scripts/translate_db_zh_to_en.py apply --in translations.csv
```

确认输出的统计信息没问题后，再执行提交：

```bash
python scripts/translate_db_zh_to_en.py apply --in translations.csv --commit
```

## 可选：扩大/缩小范围

- 扫全库所有字符串列：`extract --scope all`
- 只扫指定表：`extract --tables mail_templates,report_tasks`
- 排除表：`extract --exclude-tables audit_logs,review_logs,execution_logs`
- 排除列：`extract --exclude-columns body_template,subject_template`
