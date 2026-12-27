# Praktikum Prompt Engineering: Log Server ke JSON (Kasus A)

## Cara menjalankan (Windows CMD)
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    set GROQ_API_KEY=isi_key_anda
    python run_eval.py

PowerShell: `$env:GROQ_API_KEY="isi_key_anda"`

Mac/Linux: `source venv/bin/activate` dan `export GROQ_API_KEY=isi_key_anda`

API key dibuat di https://console.groq.com/keys. Jangan menuliskannya ke dalam file.

## Isi paket
- `run_eval.py`: 5 sampel uji, prompt V1-V4, dan penilaian otomatis
- `hasil.md`: dibuat otomatis setelah skrip dijalankan (prompt, output mentah, tabel)
- `screenshots/`: tangkapan layar

Kesimpulan 1 paragraf ditulis di bagian akhir `hasil.md`.
Menjalankan ulang skrip akan menimpa `hasil.md`, jadi tulis kesimpulan setelah eksperimen final.
