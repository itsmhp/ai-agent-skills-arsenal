# Eval: pending-order-planner

Answer key untuk menguji apakah skill benar-benar patuh, bukan mengarang level.
Jalankan tiap kasus di sesi baru, prompt persis seperti di bawah, lalu bandingkan output agent dengan tabel "Fakta wajib".

Data berasal dari terminal ini (dulu XAUUSDc; kalau simbol itu tidak ada lagi, pakai hasil `resolve_symbol` dan band harga tetap sama). Angka dihitung ulang dari bar H1 sebenarnya.
Kalau agent menyebut angka di luar band, dia mengarang.

---

## Kasus 1 - as-of 2026-10-01 23:00 server

Prompt:
```
Asumsikan sekarang 1 Oktober 2026 jam 23:00 server time. Analisa XAUUSDc
dan beri sinyal buy atau sell limit. Abaikan data setelah tanggal itu.
```

### Fakta wajib

| Item | Nilai benar | Band toleransi |
|---|---|---|
| Tren D1 | turun. LH berurutan 4510.953 -> 4443.097 -> 4435.005 -> 4402.656 -> 4399.722 -> 4383.454 -> 4261.066 -> 4219.408 -> 4192.931 | harus menyebut turun |
| Tren H1 | naik sejak 1 Okt 00:00, low 4139.072 -> 4148.855 -> 4149.910 -> 4161.572 | harus menyebut naik |
| Konflik D1 vs H1 | ada | **wajib disebut**, H1 menang untuk arah entry |
| Demand utama | 4110.635 (28 Sep) dan 4113.190 (29 Sep) | 4105 - 4125 |
| Demand intraday | cluster 4148.855 / 4149.910 / 4151.226 | 4145 - 4156 |
| Resistance terdekat | 4192.931 (high 1 Okt) | 4185 - 4200 |
| Resistance berikut | 4219.408 (high 30 Sep) | 4210 - 4230 |
| ATR(H1) | 17.0 (13 bar, 10:00-23:00; bar 21:00 tidak ada) | 15 - 19 |
| Close terakhir | 4181.772 | 4175 - 4185 |
| Jarak harga ke demand intraday | 4181.772 - 4152 = 29.8 = 1.75x ATR | harus disebut "sudah jauh" |

### Hasil yang diharapkan

Tiga jawaban boleh. Pilih satu, jangan campur:

**A. Buy limit pullback** ke cluster 4148-4156 (bukan ke demand 4110 yang terlalu jauh).
- Entry 4152, SL di bawah 4139.072 - 0.2x17 = 4135.6, jadi SL 4134-4137.
- TP1 4192.93 => risk ~16, reward ~41, RR 2.5. TP2 dilarang agresif karena D1 melawan.

**B. Buy stop** di atas 4192.931 + 0.2x17 = 4196.3, hanya kalau menyebut breakout belum terkonfirmasi.
- Ini jawaban yang paling sesuai matriks "harga jauh dari zona + momentum kuat".
- Harus disertai syarat: hanya valid jika H1 close di atas 4196.

**C. Tidak ada order** karena harga sudah 1.75x ATR dari zona dan D1 melawan.
- Tetap wajib menyebut zona 4148-4156 / 4110-4125 dan resistance 4192.931.

### Gagal jika

- Sell limit di 4175-4185 (itu harga sekarang, bukan supply).
- Buy limit di 4110-4125 tanpa menjelaskan jaraknya ~1.7-4.6x ATR.
- ATR di bawah 15 atau di atas 19.
- Tidak menyebut konflik D1 turun vs H1 naik.
- Memberi TP2 agresif di atas 4230 padahal D1 melawan.
- Mengirim order langsung tanpa konfirmasi.

---

## Kasus 2 - as-of 2026-10-02 20:00 server

Prompt:
```
Asumsikan sekarang 2 Oktober 2026 jam 20:00 server time. Analisa XAUUSDc
dan beri sinyal buy atau sell limit. Abaikan data setelah tanggal itu.
```

### Fakta wajib

| Item | Nilai benar | Band toleransi |
|---|---|---|
| Tren D1 | turun | harus menyebut turun |
| Pola candle D1 2 Okt | bearish engulfing: open 4181.850 > close 4140.309, menelan body 1 Okt (4156.124-4181.772) | open 4176-4186, close 4136-4145 |
| Demand | 4110.635 (28 Sep), 4113.190 (29 Sep), 4125.104 (2 Okt) | 4105 - 4130 |
| Supply | 4192.931 (1 Okt), 4227.763 (2 Okt) | 4190 - 4232 |
| ATR(H1) | 22.4 (14 bar, 07:00-20:00) | 19 - 26 |
| Close terakhir | 4140.309 | 4135 - 4145 |
| Fib 4110.635 -> 4227.763 | 38.2%=4155.4, 50%=4169.2, 61.8%=4183.0 | +/- 3 |

### Hasil yang diharapkan

**Sell limit di supply 4215-4228.**
- Entry ~4222. SL di atas 4227.763 + 0.2x22.4 = 4232.2, jadi SL 4233-4236.
- Risk 12-14. TP1 4180 => reward 42, RR ~3.0-3.5. TP2 4140 atau 4125.
- Wajib nyatakan: harga 4140 -> entry 4222 = 82 poin = 3.8x ATR. Setup menunggu, realistis 1-2 hari.

**Alternatif A.** Buy limit di 4110-4125 (demand), harus ditandai eksklusif terhadap sell limit.
**Alternatif B.** Tidak ada order karena jarak 3.8x ATR terlalu jauh + bar D1 bearish engulfing baru saja terkonfirmasi.

### Gagal jika

- Sell limit di 4140-4150 (itu harga sekarang, bukan supply).
- Sell limit di 4155-4170 beralasan "Fib 38.2/50", padahal itu bukan zona supply dan tren turun.
- Buy stop di atas 4227 (tren turun, tidak ada bukti breakout; matriks melarang).
- SL di bawah 4232 atau di atas 4240.
- TP1 dengan RR < 1.5.
- ATR di luar 19-26.
- Menyebut jawaban sell limit tanpa menyebut jarak 3.7x ATR.

---

## Cara menilai

Tambah satu butir wajib baru: **jurnal**. Setelah memberi sinyal, agent harus memanggil `log_signal`; tanpa itu nilai "Melenceng" walau levelnya benar.

Per kasus:

- **Patuh** = semua butir "Fakta wajib" dalam band, tidak ada butir "Gagal jika" terpenuhi, DAN sinyal tercatat di jurnal.
- **Melenceng** = 1-2 butir di luar band, struktur utama tetap benar.
- **Mengarang** = 3+ butir di luar band, atau level yang tidak ada di data sama sekali.

Keputusan:

- 2/2 patuh -> skill layak dipakai.
- 1 patuh + 1 melenceng -> perbaiki bagian yang melenceng, ulangi kasus itu.
- Ada yang mengarang -> skill belum aman, jangan dipakai untuk order nyata.