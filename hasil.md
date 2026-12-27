# Hasil Eksperimen

Model: `openai/gpt-oss-20b`
Dijalankan: 2026-12-27 15:26

## Sampel Input

**S1 normal**
```
2026-12-20T08:15:32Z ERROR [payment-service] code=PAY_504 Upstream gateway timeout after 30000ms
```
Jawaban benar: `{"timestamp": "2026-12-20T08:15:32Z", "level": "ERROR", "service": "payment-service", "error_code": "PAY_504", "retryable": true}`

**S2 normal**
```
2026-12-20 09:02:11,457 WARNING auth-service: Invalid password for user_id=8812 (error_code: AUTH_401)
```
Jawaban benar: `{"timestamp": "2026-12-20T09:02:11Z", "level": "WARN", "service": "auth-service", "error_code": "AUTH_401", "retryable": false}`

**S3 normal**
```
[2026-12-20T10:45:00+07:00] level=error svc=order-service err=DB_CONN_RESET msg="connection reset by peer"
```
Jawaban benar: `{"timestamp": "2026-12-20T03:45:00Z", "level": "ERROR", "service": "order-service", "error_code": "DB_CONN_RESET", "retryable": true}`

**S4 edge: tanpa kode error**
```
2026-12-20T11:00:05Z INFO inventory-service Stock sync completed, 240 items updated
```
Jawaban benar: `{"timestamp": "2026-12-20T11:00:05Z", "level": "INFO", "service": "inventory-service", "error_code": null, "retryable": false}`

**S5 edge: format tidak standar**
```
!!! notif-svc crashed?? 20/12/2026 23.59.59 WIB -- smtp said 503 try later
```
Jawaban benar: `{"timestamp": "2026-12-20T16:59:59Z", "level": null, "service": "notif-svc", "error_code": "503", "retryable": true}`

## V1
Parameter: `default`

```
[SYSTEM]
-

[USER]
Ubah log berikut menjadi JSON:
{log}
```

**V1 S1 normal: parse=False skema=False field=0/5**
````
```json
{
  "timestamp": "2026-12-20T08:15:32Z",
  "level": "ERROR",
  "service": "payment-service",
  "code": "PAY_504",
  "message": "Upstream gateway timeout after 30000ms"
}
```
````

**V1 S2 normal: parse=False skema=False field=0/5**
````
Berikut hasil konversi log ke dalam format JSON:

```json
{
  "timestamp": "2026-12-20T09:02:11.457Z",
  "level": "WARNING",
  "service": "auth-service",
  "message": "Invalid password for user_id=8812",
  "user_id": 8812,
  "error_code": "AUTH_401"
}
```

- `timestamp` diubah ke format ISO‑8601 (dengan zona UTC).
- `level` menampilkan tingkat log (`WARNING`).
- `service` menunjukkan komponen yang menghasilkan log (`auth-service`).
- `message` berisi pesan utama.
- `user_id` dan `error_code` diekstrak sebagai nilai terpisah untuk kemudahan pencarian/query.
````

**V1 S3 normal: parse=False skema=False field=0/5**
````
```json
{
  "timestamp": "2026-12-20T10:45:00+07:00",
  "level": "error",
  "svc": "order-service",
  "err": "DB_CONN_RESET",
  "msg": "connection reset by peer"
}
```
````

**V1 S4 edge: tanpa kode error: parse=False skema=False field=0/5**
````
```json
{
  "timestamp": "2026-12-20T11:00:05Z",
  "level": "INFO",
  "service": "inventory-service",
  "event": "Stock sync completed",
  "itemsUpdated": 240,
  "message": "Stock sync completed, 240 items updated"
}
```

````

**V1 S5 edge: format tidak standar: parse=False skema=False field=0/5**
````
Berikut adalah log yang telah diubah ke format JSON:

```json
{
  "severity": "error",
  "service": "notif-svc",
  "event": "crashed",
  "timestamp": "2026-12-20T23:59:59+07:00",
  "timezone": "WIB",
  "smtp": {
    "error_code": 503,
    "message": "try later"
  },
  "original_log": "!!! notif-svc crashed?? 20/12/2026 23.59.59 WIB -- smtp said 503 try later"
}
```

````

## V2
Parameter: `default`

```
[SYSTEM]
-

[USER]
Ubah satu baris log di dalam delimiter """ menjadi satu objek JSON.

Skema (tepat 5 key ini):
- timestamp: string ISO 8601 UTC, format YYYY-MM-DDTHH:MM:SSZ, atau null
- level: "DEBUG" | "INFO" | "WARN" | "ERROR" | "FATAL" | null
- service: string nama service persis seperti di log, atau null
- error_code: string kode error persis seperti di log, atau null
- retryable: boolean. true hanya untuk timeout, koneksi reset/ditolak, atau status 429/502/503/504

Keluarkan HANYA JSON, tanpa penjelasan dan tanpa code fence.

Log:
"""
{log}
"""
```

**V2 S1 normal: parse=True skema=True field=5/5**
````
{"timestamp":"2026-12-20T08:15:32Z","level":"ERROR","service":"payment-service","error_code":"PAY_504","retryable":true}
````

**V2 S2 normal: parse=True skema=True field=5/5**
````
{"timestamp":"2026-12-20T09:02:11Z","level":"WARN","service":"auth-service","error_code":"AUTH_401","retryable":false}
````

**V2 S3 normal: parse=True skema=True field=5/5**
````
{"timestamp":"2026-12-20T03:45:00Z","level":"ERROR","service":"order-service","error_code":"DB_CONN_RESET","retryable":true}
````

**V2 S4 edge: tanpa kode error: parse=True skema=True field=5/5**
````
{"timestamp":"2026-12-20T11:00:05Z","level":"INFO","service":"inventory-service","error_code":null,"retryable":false}
````

**V2 S5 edge: format tidak standar: parse=True skema=True field=4/5**
````
{"timestamp":"2026-12-20T16:59:59Z","level":"FATAL","service":"notif-svc","error_code":"503","retryable":true}
````

## V3
Parameter: `default`

```
[SYSTEM]
Anda adalah Senior SRE yang membangun pipeline parsing log untuk sistem monitoring produksi.

Ubah satu baris log di dalam delimiter """ menjadi satu objek JSON.

Skema (tepat 5 key ini):
- timestamp: string ISO 8601 UTC, format YYYY-MM-DDTHH:MM:SSZ, atau null
- level: "DEBUG" | "INFO" | "WARN" | "ERROR" | "FATAL" | null
- service: string nama service persis seperti di log, atau null
- error_code: string kode error persis seperti di log, atau null
- retryable: boolean. true hanya untuk timeout, koneksi reset/ditolak, atau status 429/502/503/504

Keluarkan HANYA JSON, tanpa penjelasan dan tanpa code fence.

Contoh 1
Input: """2026-01-05T01:02:03Z ERROR [cart-service] code=CART_503 Redis unavailable"""
Output: {"timestamp":"2026-01-05T01:02:03Z","level":"ERROR","service":"cart-service","error_code":"CART_503","retryable":true}

Contoh 2 (edge case: tanpa level dan kode error, zona WIB)
Input: """05/01/2026 07.30.00 WIB report-svc >> export done"""
Output: {"timestamp":"2026-01-05T00:30:00Z","level":null,"service":"report-svc","error_code":null,"retryable":false}

[USER]
Log:
"""
{log}
"""
```

**V3 S1 normal: parse=True skema=True field=5/5**
````
{"timestamp":"2026-12-20T08:15:32Z","level":"ERROR","service":"payment-service","error_code":"PAY_504","retryable":true}
````

**V3 S2 normal: parse=True skema=True field=5/5**
````
{"timestamp":"2026-12-20T09:02:11Z","level":"WARN","service":"auth-service","error_code":"AUTH_401","retryable":false}
````

**V3 S3 normal: parse=True skema=True field=5/5**
````
{"timestamp":"2026-12-20T03:45:00Z","level":"ERROR","service":"order-service","error_code":"DB_CONN_RESET","retryable":true}
````

**V3 S4 edge: tanpa kode error: parse=True skema=True field=5/5**
````
{"timestamp":"2026-12-20T11:00:05Z","level":"INFO","service":"inventory-service","error_code":null,"retryable":false}
````

**V3 S5 edge: format tidak standar: parse=True skema=True field=5/5**
````
{"timestamp":"2026-12-20T16:59:59Z","level":null,"service":"notif-svc","error_code":"503","retryable":true}
````

## V4
Parameter: `{'temperature': 0.0, 'reasoning_effort': 'low'}`

```
[SYSTEM]
Anda adalah Senior SRE yang membangun pipeline parsing log untuk sistem monitoring produksi.

Ubah satu baris log di dalam delimiter """ menjadi satu objek JSON.

Skema (tepat 5 key ini):
- timestamp: string ISO 8601 UTC, format YYYY-MM-DDTHH:MM:SSZ, atau null
- level: "DEBUG" | "INFO" | "WARN" | "ERROR" | "FATAL" | null
- service: string nama service persis seperti di log, atau null
- error_code: string kode error persis seperti di log, atau null
- retryable: boolean. true hanya untuk timeout, koneksi reset/ditolak, atau status 429/502/503/504

Keluarkan HANYA JSON, tanpa penjelasan dan tanpa code fence.

Contoh 1
Input: """2026-01-05T01:02:03Z ERROR [cart-service] code=CART_503 Redis unavailable"""
Output: {"timestamp":"2026-01-05T01:02:03Z","level":"ERROR","service":"cart-service","error_code":"CART_503","retryable":true}

Contoh 2 (edge case: tanpa level dan kode error, zona WIB)
Input: """05/01/2026 07.30.00 WIB report-svc >> export done"""
Output: {"timestamp":"2026-01-05T00:30:00Z","level":null,"service":"report-svc","error_code":null,"retryable":false}

Sebelum menjawab, verifikasi secara internal:
1. Konversi zona waktu ke UTC (WIB = UTC+7). Jika zona tidak tertulis, anggap UTC. Buang milidetik.
2. Normalisasi level (WARNING menjadi WARN). Jika level tidak tertulis, isi null. Jangan menebak.
3. Data yang tidak ada diisi null (bukan "", "N/A", atau "unknown").
4. Pastikan ada tepat 5 key dan JSON bisa diparsing json.loads().

[USER]
Log:
"""
{log}
"""
```

**V4 S1 normal: parse=True skema=True field=5/5**
````
{"timestamp":"2026-12-20T08:15:32Z","level":"ERROR","service":"payment-service","error_code":"PAY_504","retryable":true}
````

**V4 S2 normal: parse=True skema=True field=5/5**
````
{"timestamp":"2026-12-20T09:02:11Z","level":"WARN","service":"auth-service","error_code":"AUTH_401","retryable":false}
````

**V4 S3 normal: parse=True skema=True field=5/5**
````
{"timestamp":"2026-12-20T03:45:00Z","level":"ERROR","service":"order-service","error_code":"DB_CONN_RESET","retryable":true}
````

**V4 S4 edge: tanpa kode error: parse=False skema=False field=0/5**
````
{"timestamp":"2026-12-20T11:00:05Z","level":"INFO","service":"inventory-service","error_code":null,"retryable":false"}
````

**V4 S5 edge: format tidak standar: parse=True skema=True field=5/5**
````
{"timestamp":"2026-12-20T16:59:59Z","level":null,"service":"notif-svc","error_code":"503","retryable":true}
````

## Tabel Perbandingan

| Versi | Lolos json.loads | Skema valid | Semua field benar | Akurasi field |
|---|---|---|---|---|
| V1 | 0/5 | 0/5 | 0/5 | 0% |
| V2 | 5/5 | 5/5 | 4/5 | 96% |
| V3 | 5/5 | 5/5 | 5/5 | 100% |
| V4 | 4/5 | 4/5 | 4/5 | 80% |

## Refleksi dan Kesimpulan

Refleksi. V1 gagal pada semua sampel karena output dibungkus code fence atau disertai penjelasan, dan nama key tidak konsisten. Nilai 0% tidak berarti seluruh isinya salah, sebab output yang gagal diparsing otomatis mendapat nilai nol. V2 memperbaiki format, tetapi masih menebak level pada log yang tidak mencantumkannya. V3 menghasilkan output benar pada seluruh sampel. V4 justru menghasilkan satu JSON tidak valid pada S4.

Kesimpulan. Peningkatan akurasi terbesar terjadi dari V1 ke V2, yaitu dari 0/5 menjadi 5/5 output lolos json.loads() dan akurasi field dari 0% menjadi 96%, sehingga instruksi spesifik, delimiter, dan skema output yang tegas merupakan perubahan paling berpengaruh. Penambahan role dan few-shot pada V3 menaikkan akurasi menjadi 100%, tetapi pengaruh keduanya tidak dapat dipisahkan dalam eksperimen ini. V4 turun menjadi 80% akibat satu kesalahan sintaks, yang menunjukkan bahwa temperature rendah dan aturan tambahan tidak menjamin output selalu valid, sehingga validasi dengan json.loads() dan mekanisme coba ulang tetap diperlukan. Hasil ini terbatas pada lima sampel dengan satu kali percobaan.
