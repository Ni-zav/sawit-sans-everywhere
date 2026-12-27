# Storyboard Video Demo — Sawit Sans Everywhere

**Hasil:** `demo-video/out/sawit-sans-everywhere-demo.mp4`  
**Format:** 1920 × 1080 @ 30 fps (H.264 `avc1` `yuv420p`, AAC stereo 48 kHz, faststart)  
**Durasi:** 32,0 detik (960 frame)  
**Arah visual:** Editorial cetak hangat ala `nairkivm/sawit-sans` (`#f6f5ec` kertas, `#0e0e0c` tinta arang, `#e61a1a` merah sawit) — tanpa gradient biru/slate gelap, tanpa kartu kaca mengambang, tanpa pill status, tanpa lampu lalu lintas macOS palsu.

## Urutan Adegan

| # | Waktu | Durasi | File | Visual & Koreografi | Suara |
| --- | --- | --- | --- | --- | --- |
| 1 | `0.0 – 4.5s` | 4,5s | `scene_01_intro.py` | Kertas `#f6f5ec`. Judul besar rata kiri **"Sawit Sans," / "di seluruh web."** (`Inter` Bold 128px, tracking rapat), garis bawah pohon sawit merah tumbuh kiri → kanan, lima lapis bukit perkebunan sawit merah naik pelan di tepi bawah. | Detak lonceng pelog minimal + pad D minor naik. |
| 2 | `4.5 – 11.0s` | 6,5s | `scene_02_wikipedia.py` | Kertas `#f6f5ec`. Header tipis `Di Wikipedia.` ↔ `Ekstensi mati`/`Ekstensi nyala`. Rekaman HiDPI `id.wikipedia.org/wiki/Dirty_Vote` (sidebar terlipat, huruf besar terbaca jelas). Garis merah 3px menyapu dari OFF ke ON. | Whoosh transisi + derau sapuan tipis + groove masuk. |
| 3 | `11.0 – 17.0s` | 6,0s | `scene_03_github.py` | Tinta `#0e0e0c`. Header `Di GitHub.` · `Ikon dan blok kode tetap utuh.` Rekaman HiDPI satu kolom `github.com/Ni-zav/sawit-sans-everywhere` digulir halus dari header & daftar file menuju contoh 4 kalimat sawit. | Whoosh + groove & melodi. |
| 4 | `17.0 – 24.0s` | 7,0s | `scene_04_typing.py` | Kertas `#f6f5ec`. Header `Saat kamu mengetik.` Lembar tulis putih polos merekam ketikan langsung: Regular (`textarea`), Bold, Italic, Bold Italic, kalimat pembanding bersih, dan `.monaco-editor` tetap monospace. | Whoosh + bunyi ketikan & denting sawit tumbuh tepat per frame. |
| 5 | `24.0 – 28.5s` | 4,5s | `scene_05_popup.py` | Tinta `#0e0e0c`. Header `Matikan kapan saja.` Popup asli berbahasa Indonesia muncul di pojok kanan bawah ikon toolbar. Klik di `+1.5s` menjeda situs, klik di `+3.0s` menyalakan lagi tanpa muat ulang. | Whoosh + klik sakelar OFF/ON. |
| 6 | `28.5 – 32.0s` | 3,5s | `scene_06_outro.py` | Tinta `#0e0e0c` dengan bukit sawit merah gelap khas poster penutup `sawit-sans`. Judul besar `Sawit Sans Everywhere`, alamat repo `github.com/Ni-zav/sawit-sans-everywhere` bergaris merah, kredit, dan catatan parodi. | Akor penutup + fade-out 1,5s. |

## Catatan Keaslian

- Semua tangkapan layar dan klip situs direkam langsung di Microsoft Edge (`device_scale_factor=2`) dengan ekstensi unpacked aktif.
- Tidak ada garis bawah pohon sawit palsu; seluruh tanda merah dihasilkan oleh tabel OpenType `calt` + `COLR` v0 di dalam font.
