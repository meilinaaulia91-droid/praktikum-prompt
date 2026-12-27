"""Praktikum prompt engineering, Kasus A: log server -> JSON (model di Groq)."""
import json, os, time
from datetime import datetime

MODEL = "openai/gpt-oss-20b"
KEYS = ["timestamp", "level", "service", "error_code", "retryable"]

# (nama, log, jawaban benar sesuai urutan KEYS)
SAMPLES = [
    ("S1 normal", "2026-12-20T08:15:32Z ERROR [payment-service] code=PAY_504 Upstream gateway timeout after 30000ms",
     ["2026-12-20T08:15:32Z", "ERROR", "payment-service", "PAY_504", True]),
    ("S2 normal", "2026-12-20 09:02:11,457 WARNING auth-service: Invalid password for user_id=8812 (error_code: AUTH_401)",
     ["2026-12-20T09:02:11Z", "WARN", "auth-service", "AUTH_401", False]),
    ("S3 normal", '[2026-12-20T10:45:00+07:00] level=error svc=order-service err=DB_CONN_RESET msg="connection reset by peer"',
     ["2026-12-20T03:45:00Z", "ERROR", "order-service", "DB_CONN_RESET", True]),
    ("S4 edge: tanpa kode error", "2026-12-20T11:00:05Z INFO inventory-service Stock sync completed, 240 items updated",
     ["2026-12-20T11:00:05Z", "INFO", "inventory-service", None, False]),
    ("S5 edge: format tidak standar", "!!! notif-svc crashed?? 20/12/2026 23.59.59 WIB -- smtp said 503 try later",
     ["2026-12-20T16:59:59Z", None, "notif-svc", "503", True]),
]

V1 = "Ubah log berikut menjadi JSON:\n{log}"

SCHEMA = """Ubah satu baris log di dalam delimiter \"\"\" menjadi satu objek JSON.

Skema (tepat 5 key ini):
- timestamp: string ISO 8601 UTC, format YYYY-MM-DDTHH:MM:SSZ, atau null
- level: "DEBUG" | "INFO" | "WARN" | "ERROR" | "FATAL" | null
- service: string nama service persis seperti di log, atau null
- error_code: string kode error persis seperti di log, atau null
- retryable: boolean. true hanya untuk timeout, koneksi reset/ditolak, atau status 429/502/503/504

Keluarkan HANYA JSON, tanpa penjelasan dan tanpa code fence."""

INPUT = '\n\nLog:\n"""\n{log}\n"""'

ROLE = "Anda adalah Senior SRE yang membangun pipeline parsing log untuk sistem monitoring produksi.\n\n"

FEWSHOT = """

Contoh 1
Input: \"\"\"2026-01-05T01:02:03Z ERROR [cart-service] code=CART_503 Redis unavailable\"\"\"
Output: {"timestamp":"2026-01-05T01:02:03Z","level":"ERROR","service":"cart-service","error_code":"CART_503","retryable":true}

Contoh 2 (edge case: tanpa level dan kode error, zona WIB)
Input: \"\"\"05/01/2026 07.30.00 WIB report-svc >> export done\"\"\"
Output: {"timestamp":"2026-01-05T00:30:00Z","level":null,"service":"report-svc","error_code":null,"retryable":false}"""

RULES = """

Sebelum menjawab, verifikasi secara internal:
1. Konversi zona waktu ke UTC (WIB = UTC+7). Jika zona tidak tertulis, anggap UTC. Buang milidetik.
2. Normalisasi level (WARNING menjadi WARN). Jika level tidak tertulis, isi null. Jangan menebak.
3. Data yang tidak ada diisi null (bukan "", "N/A", atau "unknown").
4. Pastikan ada tepat 5 key dan JSON bisa diparsing json.loads()."""

V2 = SCHEMA + INPUT
V3_SYS = ROLE + SCHEMA + FEWSHOT
V4_SYS = V3_SYS + RULES

# (system prompt, user prompt, parameter). V1-V3 memakai parameter default.
VERSIONS = {
    "V1": (None, V1, {}),
    "V2": (None, V2, {}),
    "V3": (V3_SYS, INPUT.strip(), {}),
    "V4": (V4_SYS, INPUT.strip(), {"temperature": 0.0, "reasoning_effort": "low"}),
}


def score(raw, expected):
    """Return (lolos json.loads, skema sesuai, jumlah field benar)."""
    try:
        data = json.loads(raw)  # sengaja tanpa membersihkan output
    except (json.JSONDecodeError, TypeError):
        return False, False, 0
    if not isinstance(data, dict):
        return True, False, 0
    schema = set(data) == set(KEYS) and isinstance(data.get("retryable"), bool)
    if schema and data["timestamp"] is not None:
        try:
            datetime.strptime(data["timestamp"], "%Y-%m-%dT%H:%M:%SZ")
        except (ValueError, TypeError):
            schema = False
    if schema:
        schema = data["level"] in ("DEBUG", "INFO", "WARN", "ERROR", "FATAL", None)
    correct = sum(k in data and data[k] == v and type(data[k]) is type(v)
                  for k, v in zip(KEYS, expected))
    return True, schema, correct


def main():
    from groq import Groq
    client = Groq(api_key=os.environ["GROQ_API_KEY"], max_retries=5)
    report = [f"# Hasil Eksperimen\n\nModel: `{MODEL}`\nDijalankan: {datetime.now():%Y-%m-%d %H:%M}\n",
              "## Sampel Input\n"]
    report += [f"**{n}**\n```\n{log}\n```\nJawaban benar: `{json.dumps(dict(zip(KEYS, e)))}`\n"
               for n, log, e in SAMPLES]
    table = ["| Versi | Lolos json.loads | Skema valid | Semua field benar | Akurasi field |",
             "|---|---|---|---|---|"]
    for ver, (system, user, params) in VERSIONS.items():
        report.append(f"## {ver}\nParameter: `{params or 'default'}`\n")
        report.append(f"```\n[SYSTEM]\n{system or '-'}\n\n[USER]\n{user}\n```\n")
        totals = [0, 0, 0, 0]
        for name, log, expected in SAMPLES:
            messages = [{"role": "system", "content": system}] if system else []
            messages.append({"role": "user", "content": user.replace("{log}", log)})
            res = client.chat.completions.create(model=MODEL, messages=messages, **params)
            raw = res.choices[0].message.content
            parsed, schema, correct = score(raw, expected)
            for i, x in enumerate([parsed, schema, correct == 5, correct]):
                totals[i] += x
            line = f"{ver} {name}: parse={parsed} skema={schema} field={correct}/5"
            print(line)
            print(raw, "\n")
            report.append(f"**{line}**\n````\n{raw}\n````\n")
            time.sleep(2)  # hindari rate limit
        p, s, a, f = totals
        table.append(f"| {ver} | {p}/5 | {s}/5 | {a}/5 | {f / 25:.0%} |")
    report += ["## Tabel Perbandingan\n", "\n".join(table),
               "\n## Refleksi dan Kesimpulan\n\n(tulis sendiri setelah melihat hasil)\n"]
    with open("hasil.md", "w", encoding="utf-8") as fh:
        fh.write("\n".join(report))
    print("\n".join(table))


if __name__ == "__main__":
    main()
