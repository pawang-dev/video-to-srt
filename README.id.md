<div align="center">

<img src="assets/social-preview.png" alt="video-to-srt: file .srt akurat dari video apa pun untuk Claude Code, Codex, dan Antigravity" width="720">

# video-to-srt

**Buat file subtitle `.srt` yang akurat dari video atau audio apa pun, dalam bahasa apa pun, dengan agen AI.**
Cocok untuk lagu, lirik, musik di bawah suara, percakapan dua orang, dan teks yang sudah tertulis di video.

[English](README.md) · [Bahasa Indonesia](README.id.md) · [pawang.dev](https://www.pawang.dev)

</div>

## Apa itu video-to-srt?

**video-to-srt adalah skill dan plugin open source yang membuat agen AI menghasilkan file subtitle `.srt` yang akurat dari sebuah video.**
Bisa dipasang di **Claude Code**, **OpenAI Codex**, dan **Google Antigravity (`agy`)**, serta di agen lain yang mendukung format `SKILL.md`.

Agen tidak hanya mengandalkan satu hasil transkripsi, tetapi mengikuti alur yang terukur:

1. **Lihat videonya dulu** (contact sheet dan profil suara) untuk tahu jenis medianya.
2. **Baca teks di layar** dengan OCR (subtitle yang sudah tertulis, caption lirik, gelembung chat).
3. **Ukur ucapan dan nyanyian** lewat pengenalan suara pada jendela pendek, sehingga tiap baris punya waktu mulai dan selesai sendiri.
4. **Susun dan validasi** `.srt` (tumpang tindih, kecepatan baca, uji parse ffmpeg).
5. **Cek cakupan**: daftar semua bagian yang ada suaranya tapi belum punya subtitle, lalu lengkapi.

> **Status:** rilis awal (v0.1.0), diuji pada video musik dan dialog sungguhan. Lihat [Keterbatasan](#keterbatasan).

## Kenapa tidak cukup dengan Whisper saja?

| Masalah pada transkrip sekali jalan | Yang dilakukan video-to-srt |
|---|---|
| Bagian nyanyian dan suara bermusik hilang atau salah dengar | Bahasa dipaksa per bagian dan diukur dengan jendela pendek |
| Bahasa salah terdeteksi di video campuran | Satu pass per bahasa |
| Teks di layar ditebak ulang (dan salah ejaan) | Teks layar dibaca dengan OCR dan dipakai untuk ejaan serta aksen |
| Lirik yang diulang muncul sekali di caption tapi dua kali di audio | Tiap pengulangan diukur dan diberi cue sendiri |
| Anda tidak tahu apa yang masih kurang | `coverage.py` menampilkan audio yang belum ber-subtitle |

## Pasang

### Claude Code

```bash
/plugin marketplace add pawang-dev/video-to-srt
/plugin install video-to-srt@pawang-dev
```

### Codex

```bash
codex plugin marketplace add pawang-dev/video-to-srt
codex plugin add video-to-srt@pawang-dev
```

### Antigravity (`agy`)

```bash
agy plugin install https://github.com/pawang-dev/video-to-srt/plugins/video-to-srt
agy plugin list
```

### Claude.ai atau agen lain yang membaca `SKILL.md`

- Unduh `video-to-srt.skill` dari [rilis terbaru](https://github.com/pawang-dev/video-to-srt/releases/latest), lalu unggah di *Settings → Capabilities → Skills*.
- Atau salin folder `plugins/video-to-srt/skills/video-to-srt/` ke folder skill agen Anda.
- Atau pakai `npx skills add pawang-dev/video-to-srt`.

## Cara pakai

Cukup minta ke agen Anda, dengan video di folder proyek atau dilampirkan:

```text
Buat file srt dari demo.mp4. Ini lagu dengan beberapa bagian ucapan.
```

```text
Subtitle saya kurang banyak baris di paruh kedua. Bandingkan song.srt dengan song.mp4 lalu perbaiki.
```

Agen memuat skill, menyiapkan kebutuhan (model diunduh dari GitHub, jadi tetap jalan di sandbox terbatas), menjalankan alurnya,
lalu mengembalikan `.srt` beserta laporan singkat: bagian mana yang terukur dan mana yang masih tebakan.

## Tanya jawab

### Bagaimana cara membuat file SRT dari video secara gratis?
Pasang video-to-srt di Claude Code, Codex, atau Antigravity, lalu minta agen men-subtitle video Anda. Model suara
(Whisper lewat sherpa-onnx) dan OCR (Tesseract) bersifat open source dan berjalan lokal.

### Kenapa SRT otomatis saya tidak sinkron atau banyak baris yang hilang?
Deteksi suara biasa membuang bagian nyanyian dan suara bermusik, serta memotong segmen di tempat yang salah. video-to-srt mengukur
waktu pada jendela pendek lalu menjalankan cek cakupan yang menampilkan setiap bagian audio aktif tanpa subtitle.

### Apakah bisa untuk lagu dan lirik?
Bisa. Lirik di caption layar dibaca bila ada, tiap baris nyanyian diukur, dan chorus yang diulang ditangani. Akurasi untuk nyanyian
dengan musik sekitar ±0,3 detik.

### Bahasa apa saja yang didukung?
Bahasa apa pun yang bisa ditangani Whisper (sekitar 100 bahasa) dan Tesseract. Bahasa dipilih per bagian, jadi video campuran
(misalnya Inggris dan Spanyol) tetap bisa.

## Keterbatasan

- Musik yang keras menurunkan akurasi. Pemisah vokal (Demucs) tidak disertakan karena ukuran unduhannya.
- Model bawaan Whisper `small`; nama, slang, dan kata dalam nyanyian bisa salah dengar. Teks OCR diutamakan bila ada.
- Backend `faster-whisper` disertakan untuk mesin tanpa batasan internet, tetapi belum diuji.
- Baru diuji pada satu video musik dan dialog. Silakan buka issue untuk jenis media lain.

## Kontribusi dan lisensi

Kontribusi sangat diterima. Baca [CONTRIBUTING.md](CONTRIBUTING.md) dan [alur kerja](docs/flow.md).
Lisensi [MIT](LICENSE) © 2026 [pawang-dev](https://www.pawang.dev).
