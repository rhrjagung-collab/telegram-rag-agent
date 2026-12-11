# Panduan ringkas penggunaan agent

## Perintah

- /start — pesan pembuka
- /help — daftar perintah
- /new — menghapus riwayat percakapan
- /status — model, jumlah file dan chunk pengetahuan
- /reload — memuat ulang folder knowledge (hanya owner)
- /upload — kirim dokumen dengan caption berisi permintaan hasil

## Cara memesan dokumen revisi

Kirim file PDF, DOCX, TXT, atau MD sebagai dokumen Telegram, dengan caption,
misalnya:

- "Perbaiki menjadi notulen rapat formal (MoM)"
- "Buat kesimpulan rapat yang netral dan berbasis bukti"
- "Tulis ulang sebagai executive summary"

Tanpa caption, agent memperbaiki dokumen menjadi ringkasan rapat formal.
Hasil dikirim kembali sebagai teks ringkas dan file .docx.

## Batasan

Hasil adalah draf yang harus ditinjau petugas berwenang. Agent tidak boleh
mengarang tanggal, nama, dasar hukum, kewenangan, tenggat, atau keputusan.
Jangan memakai hasil sebagai dokumen resmi tanpa verifikasi.
