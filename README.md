# Sawit Sans Everywhere

Ekstensi Chrome dan Firefox yang menampilkan setiap halaman web dalam [Sawit Sans](https://nairkivm.github.io/sawit-sans/), font parodi karya Fikri Aulyanor ([@nairkivm](https://x.com/nairkivm)) yang mendeteksi 413 frasa kritik ke pemerintah lewat aturan OpenType lalu menggarisbawahinya dengan barisan pohon sawit merah.

![Perbandingan dua catatan yang sama saat ekstensi mati dan nyala. Saat nyala, frasa seperti tidak becus, omon-omon, badut, dan tajam ke bawah mendapat garis bawah pohon sawit merah, sedangkan kalimat pembanding bersih.](docs/before-after.png)

> **Parodi.** Proyek ini tidak berafiliasi dengan pemerintah, lembaga negara, atau perusahaan sawit mana pun. Garis merah bukan penilaian benar atau salah, dan ekstensi ini bukan alat sensor.

Terinspirasi dari [Slop Sans Everywhere](https://github.com/NousResearch/slop-sans-extension). Bekerja di halaman web biasa, di dalam kotak ketik saat kamu mengetik, di Shadow DOM, serta di Google Docs dan Sheets. Kamu bisa [menyalakan dan mematikannya](#nyalakan-dan-matikan) langsung dari toolbar, untuk semua situs atau satu situs saja.

## Pasang

### Chrome (juga Edge / Brave / Chromium 119+)

1. **[Unduh sawit-sans-everywhere.zip](https://github.com/Ni-zav/sawit-sans-everywhere/releases/latest/download/sawit-sans-everywhere.zip)** (atau clone repo ini) lalu ekstrak ke folder permanen. Chrome menjalankan ekstensi langsung dari folder itu.
2. Buka `chrome://extensions` di bilah alamat.
3. Nyalakan **Developer mode** di pojok kanan atas.
4. Klik **Load unpacked**, lalu pilih folder yang langsung berisi `manifest.json`.
5. Muat ulang tab yang sudah terbuka.

### Firefox (140+)

Firefox hanya menyimpan add-on yang ditandatangani Mozilla. Add-on yang belum ditandatangani akan hilang saat Firefox ditutup dan perlu dimuat ulang.

1. Unduh dan ekstrak file yang sama: [sawit-sans-everywhere.zip](https://github.com/Ni-zav/sawit-sans-everywhere/releases/latest/download/sawit-sans-everywhere.zip).
2. Buka `about:debugging#/runtime/this-firefox`.
3. Klik **Load Temporary Add-on...**, lalu pilih `manifest.json` di dalam folder ekstensi.
4. Muat ulang tab yang sudah terbuka.

### Cek apakah berhasil

Buka artikel Wikipedia Indonesia [Dirty Vote](https://id.wikipedia.org/wiki/Dirty_Vote), atau ketik salah satu kalimat ini di kotak ketik maupun Google Docs:

- `Pemerintah tidak becus mengurus banjir.`
- `Menteri cuma omon-omon.`
- `DPR isinya badut semua.`
- `Hukum tajam ke bawah.`

Teksnya berubah ke Sawit Sans (lengkap dengan bobot Regular, Bold, Italic, dan Bold Italic asli) dan frasa yang cocok langsung ditandai barisan pohon sawit merah — sepenuhnya kerja font, tanpa skrip pemindai teks:

![Artikel Wikipedia Indonesia Dirty Vote dengan Sawit Sans Everywhere aktif, menampilkan garis bawah pohon sawit merah di bawah nama Dandhy Dwi Laksono, Bivitri Susanti, Feri Amsari, dan Zainal Arifin Mochtar](docs/wikipedia.png)

## Nyalakan dan matikan

Klik ikon kepingan puzzle di toolbar browser, lalu pilih **Sawit Sans Everywhere**:

<img src="docs/popup.png" width="292" alt="Popup ekstensi dengan dua centang: Pakai Sawit Sans dan Di id.wikipedia.org">

- **Pakai Sawit Sans** menyalakan atau mematikan ekstensi di semua situs.
- **Di [situs ini]** menyalakan atau mematikan ekstensi khusus untuk situs yang sedang dibuka.

Halaman biasa langsung berubah tanpa muat ulang. Khusus Google Docs dan Sheets, tab aktif memuat ulang dirinya sendiri.

## Video demo

Video demo 32 detik (1080p, 30 fps) dibuat dengan [`fframes-py`](https://github.com/Scr44gr/fframes-py) dan rekaman browser Microsoft Edge asli di folder [`demo-video/`](demo-video/). Unduh MP4 hasilnya dari [rilis GitHub terbaru](https://github.com/Ni-zav/sawit-sans-everywhere/releases/latest), atau bangun ulang sendiri:

```bash
pip install fframes-py playwright pillow numpy
python demo-video/capture.py
python demo-video/audio.py
python demo-video/build.py --render
```

## Kalau ada yang aneh

| Gejala | Solusi |
| --- | --- |
| "Manifest file is missing or unreadable" | Salah pilih folder. Pilih folder yang langsung berisi `manifest.json`. |
| Tidak ada yang berubah di suatu halaman | Muat ulang tab. Browser memblokir ekstensi di halaman internal (`chrome://`, `about:`, toko ekstensi). |
| Huruf berubah tapi tidak ada pohon sawit | Halaman tersebut mungkin tidak memuat frasa dari daftar 413 frasa Sawit Sans. Coba ketik `Pemerintah tidak becus mengurus banjir.` di kotak ketik. |
| Tidak bekerja di file lokal (`file://`) | Di `chrome://extensions`, buka **Details** untuk Sawit Sans Everywhere lalu nyalakan **Allow access to file URLs**. |
| Tampilan situs jadi rusak | Matikan ekstensi khusus untuk situs itu lewat popup di toolbar. |

## Yang perlu diketahui

- **Semuanya terjadi di dalam font.** Sawit Sans memakai aturan OpenType `calt` (contextual alternates) dan lapisan warna `COLR`/`CPAL`. Teks tidak diubah, disensor, dicatat, atau dikirim ke mana pun.
- **Ganti baris bisa memotong garis.** Karena browser membentuk teks per baris, frasa atau pemicu yang terpotong ke baris berikutnya bisa kehilangan sebagian garisnya.
- **Sarkasme dan slang halus masih lolos**, dan kata pemicu (`pemerintah`, `menteri`, `dpr`, dll.) harus muncul sebelum frasa umum dalam kalimat yang sama.
- **Matematika, editor kode, terminal, dan font ikon dibiarkan utuh.** Ekstensi melewati KaTeX, MathJax, Monaco, Ace, xterm, kelas ikon umum, serta selektor font ikon dari stylesheet yang bisa dibaca. Rentang `unicode-range` di `@font-face` juga dibatasi tepat ke karakter yang dimiliki Sawit Sans.
- **Google Docs dan Sheets** menukar font langsung di panggilan `CanvasRenderingContext2D` dan menggabungkan kata yang terpisah per spasi agar frasa tetap terbaca di layar tanpa mengubah isi dokumen asli.

## Privasi

Browser menampilkan peringatan bahwa ekstensi dapat membaca dan mengubah data di semua situs karena ekstensi menyuntikkan stylesheet font ke tiap halaman. Ekstensi ini tidak punya server, tidak membuat permintaan jaringan, dan tidak mengumpulkan data apa pun. Hanya pilihan nyala/mati yang disimpan secara lokal di `chrome.storage.local`.

## Cara kerja

| File | Tugas |
| --- | --- |
| `manifest.json` | Manifest MV3 yang jalan di Chrome dan Firefox. |
| `font.css` | Mendaftarkan empat gaya `Sawit Sans` (Regular, Bold, Italic, Bold Italic). |
| `content.js` | Memasang Sawit Sans ke dokumen dan shadow root, menangani sakelar nyala/mati, serta melewati selektor ikon/kode/matematika. |
| `shadow-main.js` | Memberi tahu `content.js` saat komponen web menambahkan shadow root baru. |
| `docs-main.js` | Menukar font canvas di Google Docs dan Sheets supaya frasa multi-kata tetap ditandai. |
| `popup.html` / `popup.js` | Popup toolbar untuk sakelar global dan per situs. |
| `tools/make_styles.py` | Membangun empat file `.woff2` dari `SawitSans.ttf` + Inter 4.1, menyesuaikan lebar garis sawit dan kerning per gaya, memetakan NBSP (`U+00A0`) ke spasi biasa, dan menjaga `.null` kosong di GID 1 agar COLR v0 tampil bersih di Windows DirectWrite/Chrome. |
| `tools/make_icons.py` | Membuat ikon ekstensi 16, 48, dan 128 px. |
| `tools/package.py` | Membungkus ekstensi ke `dist/sawit-sans-everywhere.zip`. |
| `demo-video/` | Proyek video demo `fframes-py` + rekaman Edge asli beserta storyboard. |

### Cara bangun ulang font

Sawit Sans asli hanya menyediakan Regular, dan browser tidak bisa menebalkan atau memiringkan font warna (`COLR`/`CPAL`) secara sintetis. Untuk membangun ulang keempat gaya dari `SawitSans.ttf` dan [Inter 4.1](https://github.com/rsms/inter/releases/tag/v4.1):

```bash
pip install fonttools brotli pillow
python tools/make_styles.py SawitSans.ttf Inter-Regular.ttf fonts/SawitSans.woff2
python tools/make_styles.py SawitSans.ttf Inter-Bold.ttf fonts/SawitSans-Bold.woff2
python tools/make_styles.py SawitSans.ttf Inter-Italic.ttf fonts/SawitSans-Italic.woff2
python tools/make_styles.py SawitSans.ttf Inter-BoldItalic.ttf fonts/SawitSans-BoldItalic.woff2
python tools/make_icons.py Inter-Bold.ttf
python tools/package.py
```

## Kredit dan lisensi

- [Sawit Sans](https://github.com/nairkivm/sawit-sans) karya Fikri Aulyanor ([@nairkivm](https://x.com/nairkivm)) — coba di [nairkivm.github.io/sawit-sans](https://nairkivm.github.io/sawit-sans/).
- Arsitektur ekstensi diturunkan dari [Slop Sans Everywhere](https://github.com/NousResearch/slop-sans-extension) oleh [Nous Research](https://github.com/NousResearch) (lisensi MIT).
- Bentuk huruf dari [Inter](https://github.com/rsms/inter) (SIL Open Font License 1.1).
- Kode ekstensi berlisensi [MIT](LICENSE). File font di `fonts/` mengikuti [SIL Open Font License 1.1](fonts/OFL.txt).
