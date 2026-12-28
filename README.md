# CreatorKu Auto

Versi awal otomatisasi dua video stickman vertikal per hari dan pengiriman ke grup Telegram.

## Jadwal
- 14.00 WIB (07.00 UTC)
- 20.00 WIB (13.00 UTC)

## Format
- MP4 vertikal 720x1280.
- Animasi stickman sederhana.
- Narasi Bahasa Indonesia melalui Edge TTS.
- Enam adegan dengan teks ringkas.

## Setup satu kali
1. Buka **Settings → Secrets and variables → Actions**.
2. Klik **New repository secret**.
3. Isi Name: \`BOT_TOKEN\`.
4. Isi Secret dengan token bot Telegram aktif. Jangan kirim token ke chat.
5. Simpan.

## Tes
Buka **Actions → CreatorKu Daily Videos → Run workflow**, pilih slot, lalu jalankan. Pastikan hasil masuk ke grup Telegram.

## Batasan
Versi ini menggunakan topik dan naskah template yang dipilih otomatis. Ini belum melakukan riset tren viral langsung atau membuat naskah orisinal dengan model AI. Edge TTS adalah layanan jaringan pihak ketiga; ketersediaan dan kebijakannya dapat berubah. GitHub Actions memiliki batas penggunaan gratis. Jadwal hanya dapat diandalkan setelah tes berhasil.
