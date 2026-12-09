---
name: pending-order-planner
description: Menentukan order pending MetaTrader 5 (buy limit, sell limit, buy stop, sell stop) dari struktur harga nyata - level entry, SL, TP1/TP2, lot, RR, expiry, level invalidasi, plus validasi teknis agar order tidak ditolak broker. Gunakan skill ini setiap kali user minta "sinyal", "buy limit", "sell limit", "buy stop", "sell stop", "entry di mana", "SL TP berapa", "scan sinyal", "analisa XAUUSD/EURUSD lalu kasih entry", atau minta rekomendasi order pending untuk simbol apa pun di MT5, termasuk saat user hanya bilang "coba scan lagi" atau "kasih sinyal dong". Jangan mengarang level tanpa menarik data history dari terminal.
compatibility: Butuh MCP metatrader5 (pre-flight wajib). marketdata opsional untuk berita.
---

# Pending Order Planner

Tujuan: satu rekomendasi order pending yang bisa langsung dipasang, dengan alasan struktural, plus batas risiko yang jujur.

Aturan inti: **limit = fade pullback**, **stop = ikut breakout**. Salah pilih tipe order adalah kesalahan paling mahal di sini, karena entry-nya bergantung pada arah harga datang.

## Alur kerja

0. **Buka jurnal dulu:** `list_signals(only_open=true)` + `signal_stats`. Kalau ada sinyal terbuka pada simbol itu, laporkan status terkininya (PENDING / FILLED / TP1_HIT / SL_HIT / CANCELLED / EXPIRED) sebelum menawarkan sinyal baru. Kalau sinyal baru berlawanan arah dengan yang belum selesai, sebut eksplisit.
1. Pre-flight: `get_account_info`, `server_time`, `get_all_positions`, `get_all_pending_orders`.
2. Catat parameter simbol dari terminal via `symbol_info` setelah `resolve_symbol`, jangan dari ingatan: `digits`, `point`, `tick_size`, `tick_value`, `contract_size`, `volume_min`, `volume_max`, `volume_step`, `stops_level`, `freeze_level`, spread aktual.
3. Cek posisi dan pending yang sudah ada pada simbol itu. Kalau sudah ada exposure searah, sinyal baru harus menyebut itu dan tawarkan skip, bukan diam-diam menambah.
4. Tarik history: `get_candles_latest` D1, H4, H1, lalu M15 untuk zona terakhir. Pakai 30-60 bar D1, 30-60 bar H4, 60-100 bar H1.
5. Hitung struktur sebelum menyimpulkan apa pun:
   - Trend: bandingkan 2 swing high dan 2 swing low terakhir (HH/HL = naik, LH/LL = turun, sisanya range).
   - Level: cluster high yang rejection berulang = supply; cluster low wick ganda = demand. Catat angka persisnya, bukan "sekitar 3600".
   - ATR(14) di H1 dari rerata true range 14 bar terakhir. Dipakai untuk padding SL dan filter jarak.
   - Fib retrace dari swing terakhir (38.2/50/61.8/78.6) untuk entry pullback.
   - Zona entry wajib dikonfirmasi cluster M15, bukan hanya H4. H4 menentukan bias, M15 menentukan harga entry.
   - Pola candle penentu: engulfing, pin bar, atau rejection wick di zona. Sebut namanya kalau ada.
6. Pilih tipe order lewat matriks di bawah. Tulis satu sinyal utama, satu alternatif maksimum.
7. Susun SL/TP, hitung RR dan risiko uang, lalu cek kelayakan lot terhadap **equity dan free margin**.
8. Nilai kualitas setup dengan Risk Grade berdasarkan alignment timeframe, kekuatan pantulan historis, kualitas zona M15, momentum menuju entry, jarak SL, dan spread. Bedakan risiko kualitas setup dari risiko uang lot.
9. Jalankan checklist validasi di bawah sebelum output. Kalau ada satu butir gagal, perbaiki levelnya, jangan tampilkan sinyal yang belum valid.
10. **Catat ke jurnal:** panggil `log_signal` untuk sinyal utama (dan alternatif kalau layak). Isi `expiry_epoch` dari `server_time`, `inval_price` + `inval_dir` (`above`/`below`) + `inval_tf` dari baris "Batal jika", `atr_h1`, `grade`, `score`. Tanpa pencatatan ini, hit rate tidak bisa dinilai.
11. Output pakai template. Jangan kirim order tanpa konfirmasi eksplisit user (jenis + harga + SL/TP).

## Siklus hidup sinyal

Status dihitung ulang dari candle tiap `list_signals`, jadi tidak pernah basi:

| Status | Arti |
|---|---|
| `PENDING` | entry belum tersentuh, order masih relevan |
| `CANCELLED` | harga close melewati level invalidasi sebelum entry |
| `EXPIRED` | entry tidak tersentuh sampai expiry |
| `FILLED` | entry terisi, belum TP/SL |
| `TP1_HIT` / `TP2_HIT` | target kena |
| `SL_HIT` | stop kena |
| `REJECTED` | SL lebih pendek dari `min_sl_atr_ratio` x ATR(H1), atau lot melebihi cap risiko — tidak dihitung hidup dan tidak memblokir level baru |

Saat user bertanya "sinyal tadi gimana", panggil `list_signals` dan laporkan status terkininya. Jangan mengarang hasil.
Kalau status `REJECTED` muncul, sinyal itu cacat sejak lahir: jangan dieksekusi, jangan diperpanjang. Buat setup baru dengan SL memadai.

## Konflik timeframe

Aturan prioritas: **TF entry menang untuk arah, TF lebih tinggi hanya filter.**

- H4 naik, H1 turun -> ikut H1 (bias bearish jangka pendek), tapi kecilkan keyakinan dan sebut konfliknya.
- H4 naik, H1 naik -> setup terkuat. Beri bobot penuh.
- D1 melawan arah entry -> turunkan target ke TP1 saja, jangan pasang TP2 agresif.

## Matriks pemilihan order

| Situasi | Order | Alasan |
|---|---|---|
| Harga di bawah supply, tren turun, menunggu pullback naik | **sell limit** di supply | entry terisi saat harga naik ke zona |
| Harga di atas demand, tren naik, menunggu pullback turun | **buy limit** di demand | entry terisi saat harga turun ke zona |
| Harga menekan resistance, ekspansi volatilitas, breakout diharapkan | **buy stop** di atas resistance + buffer | limit akan terlewat karena harga tidak turun dulu |
| Harga menekan support, breakdown diharapkan | **sell stop** di bawah support - buffer | limit akan terlewat karena harga tidak naik dulu |
| Harga sudah jauh dari zona (> 1.5x ATR) dan momentum kuat | **stop order** di retest level / breakout | limit di zona lama tidak akan tersentuh |
| Range sempit, tidak ada tren, harga di tengah range | tidak ada order | edge terlalu tipis; lebih baik tunggu tepi range |

Buffer untuk stop order: 0.2-0.3x ATR di luar level, supaya tidak kena spike bayangan.

Klarifikasi jarak: baris "> 1.5x ATR" di matriks menilai harga sekarang terhadap zona, untuk memutuskan apakah entry market/stop masih masuk akal. Untuk order **limit**, jarak pending ke harga boleh lebih besar karena pending memang menunggu harga datang. Tapi kalau jarak entry > 3x ATR(H1) dari harga sekarang, sebut eksplisit "setup menunggu, bisa X hari" dan turunkan prioritas sinyal. Jangan menyembunyikan jarak jauh.

## SL, TP, RR

- SL: di luar zona, bukan di dalam. Sell -> di atas high zona + 0.2x ATR. Buy -> di bawah low zona - 0.2x ATR. Stop order -> kembali ke sisi dalam level yang ditembus.
- Jarak entry ke SL **wajib** >= `stops_level` (dalam point) x `point`, dan lebih besar dari spread + freeze distance. Kalau tidak, lebarkan SL atau batalkan setup; jangan kirim order yang pasti ditolak.
- TP1: level struktur berlawanan terdekat, target minimal RR 1.5. Tutup 50-70% posisi di TP1 lalu geser SL ke breakeven untuk sisa.
- TP2: swing high/low berikutnya atau ekstensi 1.272-1.618 dari swing terakhir.
- Tolak setup dengan RR < 1.5. Kalau RR kurang, perbaiki entry atau kecilkan zona; jangan lebarkan TP tanpa alasan struktur.
- Sertakan level invalidasi: harga close di balik level itu = setup mati, batalkan pending.

## Lot dan risiko

Risk money = |entry - SL| x `contract_size` x lot. Pakai `contract_size` dari terminal, jangan angka hafalan. Untuk akun cent, hasil dalam USC.

- Target risiko 1-2% equity. Maksimum 5%.
- **Cap keras:** kalau `volume_min` x |entry-SL| x contract_size > 2% equity, jangan tampilkan sinyal sebagai layak. Tulis: "risiko minimum X% equity melebihi target; setup ini tidak layak dengan lot minimum. Tunggu setup dengan SL lebih pendek." Sertakan saran jarak SL maksimum yang membuat risiko <= 2%: `SL_max = 0.02 x equity / (volume_min x contract_size)`.
- Kalau lot minimum memaksa 2-5% equity, tampilkan sebagai peringatan tegas dan sarankan hanya satu posisi terbuka.
- Cek `free margin` cukup untuk margin order, bukan hanya equity.
- Sebutkan spread aktual dan bandingkan relatif ke jarak SL. Tolak tampil kalau spread > 20% jarak SL (jangan hanya peringatkan).
- Normalisasi semua harga ke `digits`/`tick_size` dan lot ke `volume_step`. Jangan menampilkan harga 4-5 desimal untuk simbol 2 desimal.
- Expiry: tulis **datetime konkret** dari `get_time_information` (server time), konversi dari 8-12 bar TF entry (biasanya H1) atau 2 hari kerja untuk swing H4. Format `YYYY.MM.DD HH:MM`. Jangan hanya menulis "12 bar H1".
- Kalau ada event high-impact (NFP/CPI/FOMC) di dalam window expiry, sebut dan minta user mempertimbangkan menunggu.

## Risk Grade

Setiap sinyal **wajib** diberi label risiko kualitas setup: `LOW`, `MEDIUM`, `HIGH`, atau `VERY HIGH`. Ini menilai probabilitas struktur bertahan, bukan besar uang yang dipertaruhkan. Lot kecil tidak menaikkan grade; lot hanya mengatur dampak kerugian.

Hitung skor, mulai dari 0:

| Kondisi | Skor |
|---|---|
| Entry melawan arah D1 | +2 |
| Entry melawan arah H4 | +2 |
| Entry melawan arah H1 | +1 |
| Zona baru / baru sekali diuji | +2 |
| Zona diuji dan ditolak minimal 2 kali | -1 |
| Ada rejection wick / engulfing M15 jelas di zona | -1 |
| Candle momentum besar (>= 1x ATR H1) menuju entry | +1 |
| Jarak entry ke SL < 1.5x ATR(H1) | +1 |
| Spread > 10% jarak SL | +1 |
| TP1 hanya 1.5R-1.8R | +1 |
| D1, H4, H1 searah dengan entry | -1 |

Konversi: `<=1` = LOW, `2-4` = MEDIUM, `5-7` = HIGH, `>=8` = VERY HIGH.

Aturan tambahan:
- **Grade diturunkan dari skor oleh `log_signal`, bukan dari labelmu.** Skor `<=1` LOW, `2-4` MEDIUM, `5-7` HIGH, `>=8` VERY HIGH. Kalau kamu menulis label beda dari skornya, yang disimpan adalah versi skor dan label aslimu dicatat di `grade_declared`. Jadi hitung skor dengan jujur, label mengikuti sendiri.
- **Skor dihitung ulang oleh `log_signal`.** Gerbang keras di `signal_log.py` menambah skor minimal dari fakta yang bisa diukur sendiri: SL < 1.5x ATR(H1) (+1), spread > 10% jarak SL (+1), entry > 3x ATR(H1) dari harga kini (+1). Kalau skor yang kamu tulis lebih kecil dari fakta, sinyal **ditolak** — jadi jangan menulis skor optimistis. SL < 0.8x ATR(H1) atau spread > 20% jarak SL ditolak total.
- **Risiko dihitung ulang oleh `log_signal`**: `|entry-sl| / tick_size * tick_value * lot` harus <= `risk_pct_max` (1% equity). Kalau lewat, sinyal ditolak walau lot-nya kelipatan valid. Hitung dulu sendiri sebelum mencatat.
- **Sertakan `atr_h1`** di `log_signal`. Tanpa itu semua gerbang di atas tidak bisa jalan dan sinyal lolos tanpa diperiksa.
- **Duplikat ditolak otomatis**: sinyal sejenis (kind + simbol sama, entry dalam 0.15%) yang masih `PENDING`/`FILLED` membuat `log_signal` mengembalikan error. Itu normal saat scan berulang — laporkan ID lama, jangan buat level baru yang hampir sama.
- **Kekuatan mantul historis** diukur dari history, bukan dugaan: hitung berapa kali zona itu disentuh lalu harga bergerak minimal 1x ATR(H1) menjauh. Zona dengan 2+ pantulan tajam lebih kuat daripada zona yang baru terbentuk dari satu candle.
- Kalau grade HIGH atau VERY HIGH, tetap tampilkan sinyal tapi tulis di Catatan bahwa setup melawan bias TF besar atau zona belum teruji, dan sarankan menunggu konfirmasi candle M15 sebelum pasang.
- Kalau tidak ada setup LOW, katakan eksplisit "tidak ada setup low risk di scan ini".
- Untuk alternatif, beri grade terpisah; jangan mewarisi grade sinyal utama.

## Sinyal utama vs alternatif

Sinyal A dan B **eksklusif** — jangan diambil bersamaan. Kalau arahnya berlawanan pada simbol yang sama, keduanya saling hedge dan biaya dobel. Tulis kalimat: "pilih satu".

## Checklist sebelum output

- [ ] SL di sisi yang benar (sell -> di atas entry, buy -> di bawah entry)
- [ ] Jarak SL >= `stops_level` x `point` dan > spread
- [ ] RR dihitung ulang dari harga yang sudah dinormalisasi, bukan dari angka mentah
- [ ] Lot kelipatan `volume_step`, dalam rentang `volume_min`..`volume_max`
- [ ] Risiko per order <= `risk_pct_max` (default 1% equity) — `log_signal` menolak kalau lewat
- [ ] Risiko dihitung pakai `tick_size` dan `tick_value` dari terminal
- [ ] Expiry berupa datetime server
- [ ] Tidak ada posisi/pending searah yang terlewat dari laporan
- [ ] Level berasal dari `get_candles_latest`, bukan hafalan
- [ ] Sinyal sudah dicatat lewat `log_signal` (termasuk `inval_price`/`inval_dir`) — kecuali user melarang

## Template output (pakai persis)

```
Harga: bid <x> / ask <y>, spread <n> poin, equity <eq> <ccy>, free margin <fm> <ccy>

Struktur (D1/H4/H1): <satu baris tren + 3-5 level kunci dengan angka>
Zona M15: <angka>
ATR(H1): <n> | Fib: <level-level>

Sinyal utama - <JENIS ORDER> | Risk Grade: <LOW/MEDIUM/HIGH/VERY HIGH, skor + alasan ringkas>
| Entry | <x> |
| SL | <x> |
| TP1 | <x> (RR <r>) |
| TP2 | <x> (RR <r>) |
| Lot | <l> |
| Risiko | <usd> = <pct>% equity |
| Expiry | <YYYY.MM.DD HH:MM> server |
| Batal jika | close <TF> <x> |
| Jurnal | id `<id>` |

Alternatif - <JENIS ORDER> (opsional, alasan singkat, Risk Grade <...>)
Pilih satu, jangan keduanya.

Catatan: <risiko, spread, lot minimum, event, bukan jaminan profit>
```

## Larangan

- Jangan mengarang level dari ingatan atau dari harga terakhir saja; wajib dari `get_candles_latest`.
- Jangan hardcode `contract_size`, `digits`, atau `volume_step`; wajib dari `symbol_info`.
- Jangan menampilkan sinyal yang gagal checklist, walau strukturnya bagus.
- Jangan menjanjikan profit atau menyebut setup "aman".
- Jangan mengirim, mengubah, atau membatalkan order tanpa instruksi eksplisit user yang menyebut jenis, harga, SL, dan TP.