# CreatorKu Auto

Repository ini menyimpan generator video dan workflow pengiriman Telegram CreatorKu.

## CreatorKu Viral Studio AI

Spesifikasi skill baru tersedia di [skills/creator-ku-viral-studio-ai/SKILL.md](skills/creator-ku-viral-studio-ai/SKILL.md).

Target skill:
- 3 video original per hari.
- Durasi final 30–50 detik, vertikal 9:16.
- Riset referensi dan tren terbaru; tidak menjanjikan viralitas.
- Visual sinematik 3D realistis, motion graphics aktif, voice-over pria dewasa Bahasa Indonesia.
- Editing, subtitle, quality check, dan pengiriman MP4 ke Telegram.
- Mengutamakan layanan gratis; render berbayar perlu izin eksplisit.

**Status implementasi:** file skill sudah ditambahkan. Workflow produksi lama di bawah masih menghasilkan dua video berbasis template 2D/stickman dan belum menjalankan riset tren langsung atau pipeline 3D baru. Jadwal tiga video belum diaktifkan sampai jam pengiriman dikonfirmasi dan workflow baru selesai diuji.

## Workflow lama

Versi awal otomatisasi dua video stickman vertikal per hari dan pengiriman ke grup Telegram.

### Jadwal lama
- 14.00 WIB (07.00 UTC)
- 20.00 WIB (13.00 UTC)

### Format lama
- MP4 vertikal 720x1280.
- Animasi stickman sederhana.
- Narasi Bahasa Indonesia melalui gTTS.
- Enam adegan dengan teks ringkas.

### Setup Telegram
1. Buka **Settings → Secrets and variables → Actions**.
2. Klik **New repository secret**.
3. Isi Name: `BOT_TOKEN`.
4. Isi Secret dengan token bot Telegram aktif. Jangan kirim token ke chat.
5. Simpan.

### Tes workflow lama
Buka **Actions → CreatorKu Daily Videos → Run workflow**, pilih slot, lalu jalankan. Pastikan hasil masuk ke grup Telegram.

### Batasan workflow lama
Workflow lama menggunakan topik dan naskah template, belum melakukan riset tren viral langsung atau membuat naskah orisinal dengan model AI. Jadwal hanya dapat diandalkan setelah tes berhasil. GitHub Actions memiliki batas penggunaan gratis.
