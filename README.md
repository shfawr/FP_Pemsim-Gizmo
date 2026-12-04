# Laporan Pemodelan dan Simulasi Sistem Produksi Gizmo

## Anggota Kelompok

| No. | Nama | NRP |
| --- | --- | --- |
| 1 |Mahirah Yasmin Aulia Mawahib |5025241095|
| 2 |Shifa Alya Dewi |5025241176|
| 3 |
Dyah Utami Kesuma Dewi |5025241186|

**Mata kuliah:** Pemodelan dan Simulasi  
**Tools:** JaamSim 2026-09  

## Ringkasan

Studi ini memodelkan sistem produksi Gizmo menggunakan JaamSim untuk mengevaluasi throughput dan antrean pada kondisi awal serta konfigurasi alternatif. Eksperimen utama mencakup 64 konfigurasi dengan 10 replikasi per konfigurasi, warm-up dua jam, dan pengamatan 120 jam. Pada basis asumsi V3, Baseline menghasilkan mean throughput 372,22 Gizmo/shift. Konfigurasi C47 menghasilkan 392,57 Gizmo/shift dengan CI 95% 390,05-395,09 dan dipilih berdasarkan pemenuhan target mean 390 serta nilai antrean terbesar antar-buffer yang paling rendah di antara konfigurasi yang lolos penyaringan. Uji konfirmasi terpisah sebanyak 20 replikasi menghasilkan mean 392,92 dengan CI 95% 391,71-394,13. Rekomendasi bersifat kondisional karena Baseline belum mereproduksi benchmark Banks sebesar 365,7 Gizmo/shift.

## Daftar Isi

- [1. Pendahuluan dan Ruang Lingkup](#1-pendahuluan-dan-ruang-lingkup)
- [2. Tujuan Studi dan Kriteria Kinerja](#2-tujuan-studi-dan-kriteria-kinerja)
- [3. Deskripsi Sistem dan Parameter Produksi](#3-deskripsi-sistem-dan-parameter-produksi)
- [4. Pemodelan Station Manual dan Parts Resupply](#4-pemodelan-station-manual-dan-parts-resupply)
- [5. Pemodelan Station Otomatis dan Operator Bersama](#5-pemodelan-station-otomatis-dan-operator-bersama)
- [6. Pemodelan Gangguan, Perbaikan, dan Waktu Istirahat](#6-pemodelan-gangguan-perbaikan-dan-waktu-istirahat)
- [7. Implementasi Objek pada JaamSim](#7-implementasi-objek-pada-jaamsim)
- [8. Rancangan Eksperimen dan Konfigurasi Alternatif](#8-rancangan-eksperimen-dan-konfigurasi-alternatif)
- [9. Pengukuran Throughput dan Analisis Statistik](#9-pengukuran-throughput-dan-analisis-statistik)
- [10. Definisi Antrean, Utilization, dan Histogram](#10-definisi-antrean-utilization-dan-histogram)
- [11. Riwayat Revisi dan Keterbatasan Validasi](#11-riwayat-revisi-dan-keterbatasan-validasi)
- [12. Evaluasi Alternatif dan Pemilihan C47](#12-evaluasi-alternatif-dan-pemilihan-c47)
- [13. Struktur Berkas dan Fungsi Data serta Verifikasi](#13-struktur-berkas-dan-fungsi-data-serta-verifikasi)
- [14. Pemetaan Data untuk Pengolahan Hasil](#14-pemetaan-data-untuk-pengolahan-hasil)
- [15. Prosedur Reproduksi dan Pengelolaan Repository](#15-prosedur-reproduksi-dan-pengelolaan-repository)
- [16. Verifikasi Model dan Klarifikasi Metodologis](#16-verifikasi-model-dan-klarifikasi-metodologis)
- [17. Kesimpulan, Glosarium, dan Daftar Sumber](#17-kesimpulan-glosarium-dan-daftar-sumber)

**Akses berkas utama:** [Baseline](models/Baseline_V3.cfg), [C47 rekomendasi](models/Recommended_C47.cfg), [C63 pembanding](models/Comparison_C63.cfg), [perbandingan 64 konfigurasi](data/Comparison_64.csv), dan [hasil konfirmasi](data/Confirmation_Summary.csv).

## 1. Pendahuluan dan Ruang Lingkup

Sistem produksi Gizmo terdiri atas enam station yang menggabungkan aktivitas manual dan otomatis. Setiap produk dipindahkan secara berurutan melalui station, dengan buffer berkapasitas terbatas sebagai tempat penyimpanan sementara. Kinerja sistem dipengaruhi oleh ketersediaan operator, parts resupply, kerusakan, perbaikan, dan waktu istirahat.

Pemodelan dilakukan menggunakan JaamSim untuk memperkirakan jumlah produk selesai, mengamati kondisi antrean, serta mengevaluasi alternatif kapasitas buffer dan jumlah operator. Simulasi digunakan untuk menilai perilaku sistem secara dinamis; animasi merupakan sarana visualisasi, sedangkan penilaian kinerja didasarkan pada output numerik.

**Ruang lingkup dokumen** meliputi deskripsi sistem, pemetaan ketentuan studi kasus ke objek JaamSim, rancangan eksperimen, definisi output, verifikasi internal, dan dasar pemilihan konfigurasi C47. Dokumen ini berfokus pada model dan hasil eksperimen. Penyusunan bill of materials, pembahasan utilization secara mendalam, dan presentasi kelompok merupakan bagian pekerjaan lanjutan yang tidak seluruhnya dicakup dalam dokumen ini.

**Hasil utama:** Baseline V3 digunakan sebagai kondisi awal, C47 V3 direkomendasikan berdasarkan pemenuhan target throughput dan pengurangan antrean, sedangkan C63 digunakan sebagai pembanding dengan throughput lebih tinggi. Pemilihan C47 berlaku pada asumsi dan aturan keputusan yang dinyatakan, bukan sebagai bukti keunggulan mutlak pada seluruh kriteria.

**Batas interpretasi:** model telah dijalankan dan diperiksa secara internal, tetapi Baseline V3 belum mereproduksi benchmark Banks. Oleh karena itu, verifikasi implementasi dan validasi terhadap studi kasus dibedakan secara tegas.

Sumber ketentuan sistem adalah PDF studi kasus Jerry Banks, bagian 5.1-5.5, halaman cetak 519-526. Hasil numerik pada dokumen berasal dari CSV V3 di folder data. Data dan bukti verifikasi disertakan agar anggota kelompok dapat menelusuri hasil, menyusun analisis, dan mereproduksi eksperimen. Daftar sumber tersedia pada bagian akhir dokumen.

## 2. Tujuan Studi dan Kriteria Kinerja

Studi kasus menggunakan desain awal sistem produksi sebagai kondisi pembanding. Desain awal ini disebut **Baseline**. Setelah kinerjanya diketahui, kapasitas buffer dan jumlah operator Station 4-5 boleh diubah dalam pilihan yang ditentukan. [S1, bagian 5.1-5.5]

| Angka atau istilah | Artinya |
| --- | --- |
| 365,7 Gizmo/shift | Hasil Baseline contoh Banks. Ini pembanding eksternal, bukan target minimum. |
| 390 Gizmo/shift | Target rata-rata produksi yang diinginkan. Alternatif boleh menghasilkan lebih dari 390. |
| Baseline V3 | Tiruan kondisi awal dengan asumsi V3 yang dijelaskan pada dokumen. |
| C47 V3 | Salah satu alternatif perubahan operator dan buffer. Bukan nama lain Baseline. |

**Tahapan studi** mencakup penyusunan Baseline sesuai deskripsi, pengukuran kinerja, identifikasi hambatan, pengujian alternatif, dan penetapan rekomendasi berdasarkan kriteria yang dinyatakan.

Satu shift berlangsung 8 jam. Operator memiliki lunch 30 menit sehingga tersedia sampai 7,5 jam kerja operator. Kerusakan dan waktu menunggu bisa mengurangi waktu produktif lagi. Mesin otomatis dapat tetap memproses barang saat operator lunch.

Hasil Baseline Banks sekitar 365,7 dengan CI tercetak 364,5-366,8. Hasil Baseline V3 adalah 372,22. Perbedaan tersebut belum sepenuhnya dijelaskan sehingga kedekatan nilai tidak digunakan sebagai dasar tunggal untuk menyatakan kesesuaian model.

Dalam contoh buku, buffer dan operator tambahan juga dipertimbangkan karena sumber daya berbiaya. Kriteria penilaian yang disampaikan kepada kelompok juga menekankan throughput dan antrean pada bottleneck. Dengan demikian, evaluasi mempertimbangkan hubungan antara throughput dan antrean, bukan hanya penambahan kapasitas buffer.

Angka peningkatan 25,5 dalam buku berasal dari 390 dikurangi batas bawah CI Baseline buku, yaitu 364,5. Angka itu bukan ambang universal untuk semua model. Pada V3, penyaringan utama menggunakan batas bawah CI throughput alternatif minimal 390; gain terhadap Baseline tetap dilaporkan.

## 3. Deskripsi Sistem dan Parameter Produksi

Satu Gizmo bergerak mengikuti gambar berikut. Buffer B2 adalah rak sebelum Station 2; B3 sebelum Station 3; demikian seterusnya. B1 berada sebelum Station 1.

![Alur logis sistem Gizmo](assets/alur_sistem.png)

Diagram menunjukkan urutan logis proses. Posisi spasial objek pada model JaamSim tetap mengacu pada layout yang telah ditetapkan.

| Station | Jenis | Assembly/proses |
| --- | --- | --- |
| 1 | Manual, parts A dan B | Uniform 38-42 detik |
| 2 | Manual, parts C dan D | Uniform 36-40 detik |
| 3 | Manual, part E | Uniform 36-40 detik |
| 4 | Assembly otomatis | 35 detik |
| 5 | Testing otomatis | 35 detik |
| 6 | Packing manual, part F | Uniform 38-42 detik |

Setiap station juga memerlukan loading 10 detik dan unloading 5 detik. Waktu 35 detik pada mesin otomatis belum termasuk dua aktivitas tersebut. Uniform berarti nilai acak di dalam rentang, bukan selalu memakai nilai tengah. [S1, Tabel 3]

## 4. Pemodelan Station Manual dan Parts Resupply

Station 1, 2, 3, dan 6 masing-masing mempunyai operator sendiri. Operator mengambil pekerjaan, loading, melakukan assembly atau packing, unloading, lalu menaruh produk pada rak berikutnya. Ia juga melakukan parts resupply dan repair bila station tersebut mengalami gangguan.

**Resupply** berarti mengambil atau menyiapkan parts baru setelah persediaan batch habis. Resupply bukan tambahan waktu pada setiap produk.

| Station | Part | Waktu resupply | Setelah setiap |
| --- | --- | --- | --- |
| 1 | A | 10 detik | 15 Gizmo |
| 1 | B | 15 detik | 10 Gizmo |
| 2 | C | 20 detik | 8 Gizmo |
| 2 | D | 15 detik | 14 Gizmo |
| 3 | E | 30 detik | 25 Gizmo |
| 6 | F, kemasan | 30 detik | 32 Gizmo |

Sebagai contoh, waktu resupply Station 1 tidak ditambahkan sebesar 25 detik pada setiap Gizmo. Penghitung batch menentukan kapan A, B, atau keduanya perlu diisi. Jika kedua batch habis pada siklus yang sama, kedua waktu resupply dijumlahkan. Penghitung CycleCount tetap berlanjut melewati warm-up.

Di file V3, Station1-3 memproses loading dan assembly. Unload_S1-3 menangani unloading 5 detik secara terpisah, sesudah ruang rak tersedia. Station 6 tetap menggabungkan load, packing, dan unload karena setelahnya adalah sink yang tidak penuh.

Split_Resupply menduplikasi token logika untuk memicu resupply. Token itu bukan Gizmo tambahan yang dijual. Gizmo asli menuju buffer berikutnya, sedangkan operator baru dilepas setelah proses resupply selesai. Jika tidak ada resupply pada siklus itu, waktunya nol.

Sebagai pemeriksaan kasar, rata-rata siklus minimum Station 1 adalah 10 + 40 + 5 + 10/15 + 15/10, sekitar 57,17 detik. Perhitungan tersebut belum memasukkan lunch, repair, blocking, dan hambatan aliran. Oleh sebab itu, estimasi siklus minimum belum mewakili throughput aktual sistem. [S1, Tabel 3 dan 5]

## 5. Pemodelan Station Otomatis dan Operator Bersama

Station 4 dan 5 masing-masing mempunyai mesin, tetapi pada Baseline hanya ada satu operator bersama. Satu operator tidak boleh melakukan dua pekerjaan manusia secara bersamaan. Namun, mesin yang sudah dimuat dapat berjalan tanpa terus memegang operator.

![Siklus logis station otomatis pada V3](assets/alur_otomatis.png)

**Seize** artinya mengambil hak memakai resource. **Release** artinya mengembalikannya. Mesin juga memiliki resource slot agar hanya satu Gizmo berada dalam siklus mesin pada satu waktu.

Pada V3, permintaan Station 5 diprioritaskan daripada Station 4; repair berprioritas 0. Dalam prioritas yang sama, umur permintaan resource digunakan. Pekerjaan yang sedang berjalan tidak diputus untuk melayani permintaan baru. Aturan ini dinyatakan sebagai asumsi, karena algoritme dispatch tidak dijelaskan lengkap dalam PDF.

Pada C47 terdapat dua operator dalam pool bersama. Ini dua orang yang sama-sama dapat melayani kedua mesin, bukan penetapan wajib satu orang khusus untuk setiap mesin.

Produk yang sudah mereservasi mesin tetapi belum mulai loading masih dihitung sebagai isi rak fisik. Sebaliknya, ruang rak downstream yang direservasi selama unloading belum dihitung sebagai barang yang sudah tiba di rak. Guard tambahan memastikan reservasi tidak menciptakan kapasitas bebas yang tidak nyata.

## 6. Pemodelan Gangguan, Perbaikan, dan Waktu Istirahat

**TTF** adalah waktu kerja sampai gangguan berikutnya. **TTR** adalah waktu perbaikan. Angka TTF eksponensial adalah rata-rata, bukan jadwal kerusakan yang pasti. [S1, Tabel 4]

| Station | Mean TTF, menit | Rentang TTR, menit |
| --- | --- | --- |
| 1 | 36 | 3-5 |
| 2 | 4,5 | 0,4-0,6 |
| 3 | 27 | 2-4 |
| 4 | 9 | 0,5-1,5 |
| 5 | 18 | 1-3 |
| 6 | Tidak ada gangguan | Tidak berlaku |

Clock_Station menghitung aktivitas kerja. Pada V3, clock mencakup aktivitas operator yang relevan, termasuk resupply manual serta load/proses/unload mesin otomatis. Waktu blocked, starved, menunggu operator, lunch operator, dan repair bukan tambahan busy-time untuk clock failure itu.

Repair membutuhkan operator. Jika operator sudah dipegang oleh aktivitas loading atau unloading yang terganggu, model tidak mengambil orang kedua untuk memperbaikinya. Jika operator belum tersedia, repair menunggu. Waktu tunggu repair termasuk kategori Down menurut konvensi pencatatan model ini.

Lunch 30 menit terjadi bersamaan setiap 8 jam; fase pertama jam 4-4,5 adalah asumsi implementasi. Aktivitas operator dan repair berhenti lalu melanjutkan sisa waktu. Proses otomatis dapat terus berjalan.

| Kondisi | Penjelasan awam |
| --- | --- |
| Blocked | Barang sudah siap melanjutkan, tetapi rak berikutnya penuh. Hambatan datang dari hilir. |
| Starved | Station tidak memperoleh barang dari rak sebelumnya. Hambatan datang dari pasokan hulu. |
| Wait for Operator | Barang atau mesin siap dilayani, tetapi operator belum melayani. |
| Down | Station mengalami gangguan atau menunggu/menjalani repair menurut definisi model. |

Antrean kecil tidak otomatis baik: rak bisa kosong karena pasokan terhenti. Sebaliknya, mengecilkan rak dapat memindahkan tunggu menjadi blocking di station hulu. Baca kondisi ini bersama throughput.

## 7. Implementasi Objek pada JaamSim

Nama objek digunakan untuk menelusuri implementasi pada CFG. Berkas CFG mendefinisikan hubungan antarobjek, waktu proses, resource yang diperlukan, serta kondisi yang mengizinkan aktivitas berjalan. [S2]

| Objek atau kelompok | Fungsi dalam bahasa sederhana |
| --- | --- |
| SourceGizmo, Refill_B1 | Menyediakan Gizmo awal dan menjaga B1 selalu empat. |
| B1 sampai B6 | Rak atau antrean fisik di depan station. |
| Station1 sampai Station6 | Server proses utama; bukan selalu seluruh siklus station. |
| Unload_S1 sampai Unload_S3 | Unloading manual yang dipisah dari load+assembly. |
| Load_Station4/5, Unload_Station4/5 | Aktivitas manusia pada dua mesin otomatis. |
| Operator_Station1/2/3/6 | Operator khusus station manual. |
| Operator_Station4_5 | Pool operator bersama untuk mesin otomatis dan repair. |
| Seize_*, Release_* | Mengambil dan melepas hak memakai resource. |
| Reserve_Machine4/5, Mesin_Station4/5 | Menjaga satu produk dalam satu siklus mesin. |
| Transfer_Gate4/5, Bx_Limit | Menahan atau mengizinkan perpindahan sesuai ruang downstream. |
| Resupply*, Split_Resupply*, CycleCount | Mengatur pengisian parts per batch. |
| TTF_*, TTR_*, Breakdown_* | Membangkitkan interval failure dan menjalankan repair. |
| Jadwal_Istirahat, Threshold_Istirahat, Jam_Kerja | Mengatur jam operator dan pause/resume repair. |
| Clock_Station*, State_Station* | Menghitung waktu failure dan mencatat kategori kondisi station. |
| Physical_B4/B5, *Guard*, ReservedRack*, ManualSlot* | Menghitung isi fisik dan memeriksa batas kapasitas/slot. |
| FinishedGizmo | Sink tempat Gizmo selesai keluar dari sistem. |

Q_ pada nama objek biasanya berarti antrean internal untuk aktivitas, bukan otomatis buffer tambahan yang boleh menambah kapasitas pabrik. Beberapa helper disembunyikan agar layout tetap terbaca. Disembunyikan tidak berarti fungsinya dihapus.

## 8. Rancangan Eksperimen dan Konfigurasi Alternatif

Ada enam pilihan yang masing-masing mempunyai dua kemungkinan. B1 selalu empat sehingga tidak menjadi variabel eksperimen. [S1, bagian 5.5]

| Variabel | Pilihan awal | Pilihan alternatif |
| --- | --- | --- |
| Operator Station 4-5 | 1 | 2 |
| Kapasitas B2 | 2 | 3 |
| Kapasitas B3 | 2 | 3 |
| Kapasitas B4 | 2 | 3 |
| Kapasitas B5 | 1 | 2 |
| Kapasitas B6 | 2 | 3 |

Jumlah kombinasi = 2 x 2 x 2 x 2 x 2 x 2 = 64. Setiap konfigurasi diulang 10 kali, sehingga eksperimen utama berisi 640 run. C01 adalah Baseline dan sudah termasuk di dalam 64; tidak ada konfigurasi ke-65.

C47 merupakan identitas konfigurasi ke-47 dalam urutan kombinasi eksperimen, bukan jumlah station atau replikasi. Parameternya: dua operator, B2-B6 = 2,3,3,2,2. C63 memakai dua operator dan 3,3,3,2,2.

Experiments_V3.cfg membaca Baseline_V3.cfg, lalu mengganti enam parameter melalui indeks skenario. File C47.cfg hanya meminta master menjalankan skenario 47. Karena itu, wrapper kecil tetap membutuhkan file master dan Baseline pada susunan folder yang benar.

**CRN, Common Random Numbers**, digunakan agar konfigurasi dibandingkan menggunakan aliran angka acak yang berpadanan. Setiap sumber stokastik mempunyai stream sendiri, dan nomor replikasi menentukan substream. Ini membantu perbandingan, bukan membuat setiap run menghasilkan angka yang sama.

V3 memakai 14 sumber acak aktif: empat assembly manual, lima TTF, dan lima TTR. Mesin otomatis 35 detik bersifat konstan dan Station 6 tidak punya failure. Buku menyebut 18 stream; model mempertahankan pemisahan sumber yang benar-benar aktif. Urutan angka acak yang dipadankan tidak berarti waktu kalender kerusakan harus sama karena waktu kerja setiap konfigurasi dapat berbeda.

## 9. Pengukuran Throughput dan Analisis Statistik

**Throughput** adalah jumlah Gizmo selesai per shift. Gizmo yang masih berada di rak, sedang diproses, atau menunggu unloading belum dihitung sebagai produk selesai.

Model menjalankan warm-up 2 jam, lalu pengamatan 120 jam. Warm-up memberi kesempatan pabrik berisi pekerjaan sebelum statistik pengamatan dikumpulkan. Penghitung statistik direset, tetapi kondisi fisik dan penghitung batch tetap berlanjut.

120 jam pengamatan sama dengan 15 shift masing-masing 8 jam. Maka:

`ThroughputPerShift = FinishedCount / 15`

Perhitungan tidak dibagi kembali dengan 7,5 jam dan tidak dikurangi lunch untuk kedua kalinya. Pengaruh lunch sudah terjadi di dalam simulasi. Produk selama warm-up tidak ditambahkan ke FinishedCount pengamatan.

Satu replikasi adalah satu percobaan lengkap. Sepuluh replikasi menggunakan substream berbeda sehingga memperlihatkan variasi hasil. Mean adalah rata-rata throughput dari replikasi, bukan jumlah semua produk dibagi sepuluh tanpa memperhitungkan shift.

CI 95% untuk mean menggambarkan ketidakpastian estimasi rata-rata. Pada eksperimen utama n=10, half-width dihitung dengan t kritis sekitar 2,262: simpangan baku dibagi akar n, lalu dikalikan t kritis. Rentang mean dikurangi dan ditambah half-width adalah CI.

**CI bukan rentang yang menjamin setiap shift atau setiap run menghasilkan angka di dalamnya.** Penyaringan alternatif menggunakan batas bawah CI minimal 390 sebagai aturan keputusan yang lebih berhati-hati daripada melihat mean saja. CI ini pointwise, bukan jaminan simultan 95% untuk seluruh pemilihan dari 64 alternatif.

Gain adalah throughput alternatif dikurangi Baseline. CI gain memakai selisih replikasi CRN berpasangan, bukan sekadar mengurangkan dua half-width. Replikasi tambahan untuk mengecek Baseline mandiri tidak dihitung sebagai konfigurasi tambahan. [S3]

## 10. Definisi Antrean, Utilization, dan Histogram

**Kapasitas buffer berbeda dari isi antrean.** Kapasitas adalah berapa barang yang boleh ditampung. Antrean rata-rata adalah berapa barang yang benar-benar menunggu, dirata-ratakan sepanjang pengamatan.

Pada C47, kapasitas B2 adalah dua, tetapi isi rata-ratanya sekitar 1,329 unit. Nilai pecahan merupakan rata-rata terhadap waktu, sedangkan jumlah fisik Gizmo tetap berupa bilangan bulat. Pada C63, kapasitas B2 adalah tiga dan isi rata-ratanya sekitar 1,894.

Working_Frac adalah bagian waktu station berada pada aktivitas kerja komposit. NativeUtilisation adalah output server proses tertentu. Keduanya tidak selalu sama karena load, unload, atau resupply dapat berada pada objek lain. Untuk keseluruhan station, gunakan definisi Working dan kondisi lainnya secara konsisten.

Down, Blocked, Starved, WaitOperator, Lunch, dan Idle memiliki definisi pada model. Satu waktu hanya masuk satu kategori dalam partisi komposit. Kategori Stopped tidak ditafsirkan seluruhnya sebagai Blocked. Definisi statistik Banks tidak diasumsikan otomatis sama.

Availability juga memiliki beberapa definisi. Availability_Calendar pada paket ini adalah satu dikurangi proporsi Down menurut kategori model; Availability_Cycle adalah Working dibagi Working+Down; NativeAvailability berasal dari server JaamSim. Definisi indikator yang digunakan harus dinyatakan secara konsisten; ukuran dengan definisi berbeda tidak digabung sebagai satu indikator.

WaitArea_s adalah luas kurva isi buffer dibagi jumlah kedatangan selama pengamatan, dalam detik. Ini estimasi berbasis area; bukan daftar waktu tunggu setiap Gizmo selesai.

![Contoh histogram okupansi B2 pada C47 V3](assets/contoh_histogram_b2.png)

Grafik di atas memakai proporsi waktu B2 berisi 0, 1, 2, atau 3 unit, dirata-ratakan antar-replikasi. Ini histogram okupansi buffer, bukan histogram waktu tunggu per Gizmo. Histogram throughput antar-replikasi dapat dibuat dari Replications_640.csv. Data waktu tunggu per Gizmo belum direkam dalam paket ini. [S3]

## 11. Riwayat Revisi dan Keterbatasan Validasi

Perjalanan revisi diperlukan karena model yang berhasil berjalan belum tentu sudah mengikuti semua perilaku soal. Hasil dari versi model berbeda tidak digabung sebagai satu sampel.

| Tahap | Yang diperiksa atau diuji | Hasil Baseline, Gizmo/shift |
| --- | --- | --- |
| Model visual awal | Layout dipertahankan; replenishment dan logika diaudit | Bukan basis data akhir V3 |
| V2 FIFO | Permintaan operator memakai waktu permintaan; kapasitas fisik dijaga | 383,37 |
| Prioritas Station 5 | Mengubah asumsi dispatch operator | 373,46 |
| Sensitivitas unloading otomatis | Ruang downstream tersedia sebelum unloading | 383,37 pada basis FIFO |
| Sensitivitas unloading manual | Unloading manual dipisah setelah ruang tersedia | 382,17 pada basis FIFO |
| V3 | Prioritas Station 5 + aturan wait-space-before-unload | 372,22 |

File sensitivitas dari audit Claude awalnya hanya diperiksa statis. Setelah itu file-file tersebut benar-benar dijalankan di JaamSim. Hasilnya dipakai untuk membedakan asumsi, bukan untuk menganggap audit statis sebagai bukti simulasi selesai.

V3 memakai aturan yang dijelaskan, diuji fungsinya, dan diterapkan konsisten ke seluruh alternatif. Posisi 85 objek lama yang diperiksa tetap sama. Helper baru disembunyikan. Pemeriksaan posisi melalui input bukan pemeriksaan visual GUI desktop.

**Mengapa belum disebut tervalidasi?** Banks melaporkan 365,7, sedangkan V3 372,22, berbeda 6,52 atau sekitar 1,78%. CI keduanya belum beririsan. PDF tidak menjelaskan dispatch dan beberapa konvensi pencatatan secara lengkap, tetapi itu belum membuktikan seluruh selisih pasti disebabkan informasi yang hilang.

Kedekatan angka tidak sendirian membuktikan model benar. Parameter TTF/TTR dan seed tidak diubah untuk memaksakan kecocokan angka; hasil audit juga tidak digunakan untuk menyatakan bahwa referensi Banks keliru. Jika dosen mewajibkan reproduksi benchmark, bagian validasi eksternal masih belum selesai. [S1, S2, S3]

## 12. Evaluasi Alternatif dan Pemilihan C47

Aturan pemilihan dinyatakan sebelum menyebut rekomendasi: **saring alternatif dengan batas bawah CI throughput minimal 390, lalu pilih nilai rata-rata antrean terbesar antar-buffer B2-B6 yang paling rendah.** B1 dikecualikan karena harus selalu penuh empat menurut soal.

Tidak ada bobot nilai dosen yang diasumsikan. Istilah antrean terbesar antar-buffer adalah indikator penyaring, bukan bukti tunggal bahwa buffer itu pasti bottleneck. Diagnosis bottleneck tetap melihat utilization, blocking, starvation, dan ketergantungan antarstation.

| Model V3 | Mean throughput | CI 95% | Antrean B2, unit |
| --- | --- | --- | --- |
| C01 | 372,22 | 370,28 sampai 374,16 | 1,418 |
| C47 | 392,57 | 390,05 sampai 395,09 | 1,329 |
| C63 | 397,65 | 395,25 sampai 400,05 | 1,894 |
| C64 | 397,65 | 395,26 sampai 400,04 | 1,894 |

Dari 64 konfigurasi V3, 12 lolos penyaringan CI. C47 mempunyai indikator antrean tersebut paling rendah di antara 12 itu. C47 memakai dua operator dan buffer 2,3,3,2,2, dengan total kapasitas B2-B6 sebanyak 12.

C63 memberi throughput lebih tinggi, tetapi antrean B2 dan total kapasitas buffer lebih besar. C64 memiliki mean numerik tertinggi, tetapi keunggulan terhadap C63 hanya sekitar 0,0067 Gizmo/shift pada sampel utama dan memerlukan satu slot buffer tambahan. Karena itu C63 dipakai sebagai pembanding praktis, bukan diklaim maksimum mutlak.

![Seluruh konfigurasi V3 menurut throughput dan antrean](assets/throughput_dan_antrean.png)

Pareto berarti tidak ada kandidat lain yang sekaligus lebih baik pada dua ukuran yang sedang dibandingkan. Tabel Pareto menampilkan beberapa pilihan; ia tidak otomatis memberi bobot mana yang lebih penting.

Karena batas bawah CI awal C47 hanya 390,05, dilakukan uji konfirmasi terpisah yang ditetapkan tetap 20 replikasi untuk C47 dan C63, dengan substream baru 101-120. Uji tidak diperpanjang sampai hasil lulus. Hasilnya tidak digabung dengan 640 run utama.

| Kandidat | Mean, n=20 | CI 95% | Antrean B2, unit |
| --- | --- | --- | --- |
| C47 | 392,92 | 391,71 sampai 394,13 | 1,324 |
| C63 | 397,71 | 396,50 sampai 398,92 | 1,901 |

Angka C47 392,57 dan 392,92 bukan dua klaim yang bertentangan: keduanya berasal dari sampel acak berbeda pada aturan model yang sama. Keduanya mendukung target mean 390. Hasil konfirmasi menambah dukungan terhadap kandidat, bukan membuktikan peringkat global terbaik atau menyelesaikan validasi Baseline.

Kalimat rekomendasi yang aman: "Pada basis asumsi V3, C47 direkomendasikan karena mendukung target mean 390 dan memiliki antrean terbesar antar-buffer paling rendah di antara konfigurasi yang lolos penyaringan CI. Rekomendasi bersifat kondisional; Baseline belum mereproduksi benchmark Banks."

## 13. Struktur Berkas dan Fungsi Data serta Verifikasi

**Data dan bukti verifikasi perlu disertakan dalam serah-terima kelompok.** Model memuat aturan sistem, data memuat hasil pengukuran, dan berkas verifikasi mendokumentasikan pemeriksaan yang dilakukan. Penyusunan grafik serta pembahasan memerlukan data numerik, sehingga screenshot animasi saja tidak memadai.

Nama Data_dan_Verifikasi merujuk pada paket unduhan. Dalam struktur repository, bahan tersebut dipisahkan menjadi folder data dan verification agar hasil eksperimen dapat dibedakan dari bukti pemeriksaan.

| Lokasi | Isinya | Dipakai untuk |
| --- | --- | --- |
| models/ | Baseline, master, shortcut C47/C63, 64 wrapper | Membuka dan menjalankan model. |
| data/ | CSV hasil, parameter, katalog output, ringkasan JSON | Analisis, tabel, histogram, dan pemeriksaan angka. |
| verification/ | CFG uji, hasil uji JSON, skrip olah ulang, desain konfirmasi | Menelusuri apakah pemeriksaan dilakukan dan bagaimana mengulangnya. |
| assets/ | Diagram dan grafik pada README/PDF | Agar ilustrasi tampil saat README dibuka di GitHub. |
| README.md dan PDF dokumentasi | Penjelasan yang sedang dibaca | Belajar model dan menyamakan pemahaman kelompok. |

CSV adalah tabel teks yang dapat dibuka dengan Excel. CFG adalah konfigurasi JaamSim. JSON menyimpan struktur parameter atau hasil pemeriksaan; biasanya tidak perlu diedit. PY adalah skrip Python untuk pengolahan ulang. PDF adalah dokumen baca, bukan file yang dijalankan JaamSim.

DAT dan REP akan dibuat JaamSim ketika model dijalankan. Paket ini sengaja tidak menyertakan DAT/REP besar atau aplikasi JaamSim. Nilai hasil aktual tetap disediakan sebagai CSV. Tidak adanya DAT/REP di ZIP tidak berarti simulasinya belum pernah dilakukan.

Serah-terima dilakukan menggunakan paket gabungan dengan struktur folder yang utuh. Wrapper konfigurasi tidak dipindahkan tanpa master dan Baseline yang dirujuknya. Pembacaan CSV tidak memerlukan eksekusi skrip Python.

## 14. Pemetaan Data untuk Pengolahan Hasil

Ringkasan model tersedia pada Shortlist, sedangkan hasil seluruh eksperimen tersedia pada Comparison. Seluruh angka C47 yang dilaporkan pada dokumen ini mengacu pada V3. [S3]

| File di data/ | Penggunaan |
| --- | --- |
| Shortlist_Baseline_C47_C63_C64.csv | Tabel inti kondisi awal dan kandidat. |
| Comparison_64.csv | Mean, CI, gain terhadap Baseline, antrean terbesar, total antrean, status target dan Pareto. |
| Configurations_64.csv | Operator dan kapasitas buffer untuk setiap ID. |
| Replications_640.csv | Seluruh 640 baris hasil replikasi. Bahan histogram throughput dan perhitungan tambahan. |
| Station_Statistics.csv | Mean dan CI Working, Down, Blocked, Starved, WaitOperator, Lunch, serta ukuran availability/utilization. |
| Buffer_Statistics.csv | Mean antrean, estimasi waktu tunggu, dan maksimum Queue asli. |
| Buffer_Occupancy_Histogram.csv | Proporsi waktu buffer berisi sejumlah unit. Untuk histogram okupansi. |
| Confirmation_Summary.csv | Ringkasan uji 20 replikasi baru per kandidat. |
| Confirmation_40_Replications.csv | Data mentah konfirmasi; pisahkan dari 640 utama. |
| Pareto_Candidates.csv | Pilihan berdasarkan throughput tinggi dan antrean rendah. |
| Pareto_With_Buffer_Capacity.csv | Pilihan Pareto dengan tambahan pertimbangan kapasitas buffer. |
| Run_Verification_640.csv | Hasil pemeriksaan internal tiap replikasi. |
| Ketentuan_dan_Implementasi.csv | Pemetaan ketentuan soal, halaman buku, dan implementasi. |
| Metrics_Catalog.json | Ekspresi JaamSim yang menghasilkan output. |

Jika kolom target_supported bernilai False, artinya batas bawah CI konfigurasi itu belum mencapai 390. Nilai tersebut bukan indikator kerusakan CFG. False pada Baseline menunjukkan bahwa desain awal belum memenuhi aturan penyaringan target. Jika Excel memakai pengaturan pemisah berbeda, impor CSV dengan pemisah koma melalui menu Data; tanpa mengubah angka hasil secara manual.

Waktu tunggu pada CSV bukan data setiap Gizmo. Untuk analisis utilization, baca definisi Working komposit dan NativeUtilisation dahulu. Dokumen menyediakan definisi dan sumber data; pembahasan utilization secara mendalam disusun sebagai bagian analisis kelompok.

## 15. Prosedur Reproduksi dan Pengelolaan Repository

**Untuk membuka model:** ekstrak paket gabungan sampai terlihat satu folder Gizmo_V3. Buka models/Baseline_V3.cfg di JaamSim. Untuk kandidat, buka models/Recommended_C47.cfg. Untuk pembanding, buka models/Comparison_C63.cfg. Periksa keterbacaan label dan koneksi pada GUI; pemeriksaan visual desktop ini belum dilakukan oleh pembuat paket.

Baseline, master, tiga uji fungsi, dan dua uji konfirmasi sudah benar-benar dijalankan secara batch/headless pada JaamSim 2026-09. Wrapper individual telah diperiksa referensi Include-nya, tetapi tidak diklaim semuanya dijalankan sendiri atau dibuka di GUI. Master sudah menjalankan seluruh 64 konfigurasi.

**Untuk mengulang Baseline atau C47:** gunakan pengaturan bawaan 10 replikasi, warm-up 2 jam, lalu pengamatan 120 jam. Run sampai selesai. JaamSim menghasilkan DAT dan REP sesuai nama file yang dijalankan. Hasil run yang belum selesai tidak dibandingkan langsung dengan ringkasan akhir pada dokumen ini.

**Untuk seluruh eksperimen:** buka models/Experiments_V3.cfg. Ini menjalankan 640 run dan dapat menghasilkan laporan besar. Pengulangan seluruh eksperimen tidak diperlukan untuk membaca data yang telah disertakan.

**Untuk konfirmasi:** verification/Confirm_C47.cfg dan Confirm_C63.cfg masing-masing menjalankan 20 replikasi dengan substream baru. Angkanya dibandingkan dengan Confirmation_Summary, bukan diharapkan persis sama dengan mean 10 replikasi utama.

**Untuk GitHub:** unggah isi folder Gizmo_V3 ke root repository: README.md, PDF, assets, models, data, verification, dan dokumen penjelas. Pertahankan nama dan posisi folder agar Include dan tautan gambar README tetap berfungsi. Agar README ditampilkan pada halaman repository, berkas hasil ekstraksi diunggah ke root repository, bukan hanya arsip ZIP. Tidak perlu mengunggah aplikasi JaamSim.

**Untuk mengolah ulang CSV setelah run baru:** Rebuild_Analysis.py membaca DAT master dan Baseline dalam models. Python standar digunakan untuk pengolahan ini. Ia tidak menjalankan JaamSim dan tidak membuat data simulasi baru. Jika DAT uji fungsi tidak tersedia, ia merujuk bukti JSON bawaan dengan label asalnya; itu bukan uji lokal baru. Hasil konfirmasi diolah terpisah.

CSV yang dikirim adalah snapshot hasil. Mengubah CFG tidak otomatis mengubah CSV atau PDF. Jika aturan model diubah lagi, jalankan dan analisis ulang konfigurasi yang terdampak; label hasil V3 tidak digunakan untuk model dengan aturan yang berbeda.

## 16. Verifikasi Model dan Klarifikasi Metodologis

Ada perbedaan antara file berhasil dibuat, parser JaamSim menerimanya, simulasi selesai, angka berhasil dianalisis, dan model tervalidasi terhadap kasus. Paket V3 memenuhi tahap pengujian internal yang dicatat, tetapi belum menutup tahap validasi benchmark.

| Uji fungsi aktual | Hasil yang diharapkan | Hasil JaamSim |
| --- | --- | --- |
| Tanpa failure/lunch, waktu tetap dan buffer besar | Station 1 melepas 7.557 unit dalam 120 jam | 7.557; produk akhir 7.551, sisanya WIP |
| Satu Gizmo; failure saat loading Station 4 | Failure 166-176 detik; produk selesai 326 detik | Sesuai |
| Failure saat unloading manual, lunch 55-65 detik | Failure mulai 52; repair selesai 72; produk selesai 336 detik | Sesuai |

Seluruh 640 run utama dan 40 run konfirmasi lolos pemeriksaan internal yang tersedia. Pemeriksaan mencakup B1, kapasitas rak termasuk reservasi, slot mesin/manual, resource operator, partisi waktu, histogram okupansi, serta late events. Baseline mandiri cocok dengan C01 dalam master. Hasil pemeriksaan tersebut mendukung konsistensi internal, tetapi tidak membuktikan bahwa seluruh kemungkinan kesalahan model telah dieliminasi.

| Pertanyaan | Jawaban singkat yang benar |
| --- | --- |
| Mengapa perlu Baseline? | Untuk mewakili kondisi awal dan menjadi pembanding alternatif. |
| Mengapa bukan langsung mengejar 365,7? | 365,7 hasil referensi. Aturan model harus benar dahulu; angka tidak boleh dipaksa. |
| Mengapa memilih C47? | Mendukung target 390 dan mempunyai antrean terbesar antar-buffer paling rendah di antara 12 konfigurasi yang lolos CI, menurut aturan yang dinyatakan. |
| Mengapa tidak C63/C64? | Throughput lebih tinggi, tetapi antrean dan kebutuhan buffer lebih besar. Pilihan bergantung pada prioritas penilaian. |
| Apakah 390 selalu tercapai setiap shift? | Tidak. Target dan CI yang diuji adalah rata-rata, bukan jaminan setiap shift. |
| Apakah model sudah valid? | Teruji secara internal dan dapat direproduksi; belum mereproduksi benchmark Banks. |
| Apa yang dikirim ke kelompok? | Model, data, bukti verifikasi, dan dokumen ini dalam struktur folder yang utuh. |

## 17. Kesimpulan, Glosarium, dan Daftar Sumber

**Model yang digunakan dalam pembahasan:** Baseline V3 untuk kondisi awal; C47 V3 untuk rekomendasi berdasarkan target-antrean; C63 sebagai pembanding throughput tinggi. C64 tersedia jika ingin menunjukkan mean numerik terbesar beserta tambahan buffernya.

**Komponen pelaporan:** parameter dan asumsi, desain eksperimen 64 x 10 dengan CRN, definisi output, tabel hasil dan CI, alasan pemilihan, hasil konfirmasi terpisah, serta keterbatasan validasi. Kelengkapan laporan kelompok tetap mencakup BOM, diagram proses bisnis dan alur model, grafik, pembahasan utilization, serta presentasi. Dokumen ini memusatkan pembahasan pada model, eksperimen, dan keterlacakan hasil; tidak menyatakan seluruh komponen tugas kelompok telah selesai.

| Istilah | Arti |
| --- | --- |
| Entity | Gizmo atau token yang bergerak dalam model. |
| Station | Tempat kegiatan produksi dilakukan. |
| Buffer | Rak penampung barang yang menunggu. |
| Resource | Kapasitas yang harus tersedia, misalnya operator atau slot mesin. |
| WIP | Barang yang masih berada dalam proses, belum menjadi produk akhir. |
| Warm-up | Waktu awal sebelum statistik pengamatan dikumpulkan. |
| Replication | Satu percobaan simulasi lengkap. |
| Seed/substream | Pengaturan aliran bilangan acak untuk pengulangan dan perbandingan. |
| Throughput | Produk selesai per satuan waktu, di sini per shift 8 jam. |
| CI | Rentang ketidakpastian estimasi mean. |
| Verifikasi | Memeriksa implementasi dan perilaku model melalui pemeriksaan yang ditentukan. |
| Validasi | Menilai kesesuaian model dengan sistem atau studi kasus untuk tujuan penggunaannya. |

**Sumber dan keterlacakan:**

- [S1] Jerry Banks, bab Simulation of Manufacturing and Material-Handling Systems, bagian 5 Manufacturing Example: An Assembly-line Simulation, halaman cetak 519-526, PDF tugas yang diberikan pengguna. Sistem pada 5.1, parameter Tabel 2-4, eksperimen pada 5.3-5.5, analisis referensi Tabel 6-7.
- [S2] models/Baseline_V3.cfg, models/Experiments_V3.cfg, dan wrapper konfigurasi dalam paket ini. Kode sumber JaamSim v2026-09 yang diperiksa untuk perilaku resource, downtime, dan statistik Queue: https://github.com/jaamsim/jaamsim/tree/v2026-09/src/main/java/com/jaamsim . Rujukan teknis didasarkan pada salinan sumber lokal yang telah diperiksa.
- [S3] data/Comparison_64.csv, Replications_640.csv, Buffer_Statistics.csv, Buffer_Occupancy_Histogram.csv, Station_Statistics.csv, dan Confirmation_Summary.csv. Angka yang dilaporkan dihitung dari hasil aktual tersebut.
- [S4] verification/Functional_Test_Results.json, Layout_Position_Check.json, Confirmation_Results.json, serta data/Run_Verification_640.csv.

Versi dokumentasi: V3, 4 Desember 2026. Pembaruan model atau data perlu diikuti pembaruan dokumentasi dan identitas versi.
