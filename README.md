# Praktikum Teori Graf (EF234304)
Kelas: A

| Nama | NRP |
| - | - |
| Luthfir Rizqy Fathullah Hanggi | 5025251081 |
| Dimas Adiyaksa | 5025251107 |
| Fathan Nurtamam Amry | 5025251177 |

## Large Monotonically Increasing
### Cara menjalankan
```bash
python LMIS.py
```
### Input
1. Masukkan urutan yang diinginkan pengguna ke kolom input `Urutan Bilangan`
2. Lakukan acak & cari

## Output
- Subsekuens terhighlight yang merupakan subsekuens large monotonically increasing

## Knight Tour A
Mencari rute kuda catur yang mengunjungi seluruh kotak papan tepat satu kali, dengan kotak akhir bebas (open tour).

Model graf
Simpul: setiap kotak papan catur
Sisi: dua kotak terhubung jika dapat ditempuh dengan satu langkah kuda (bentuk L)
Knight's Tour = mencari jalur Hamilton pada graf tersebut
Algoritma

Backtracking (DFS) dengan heuristik Warnsdorff: dari kotak saat ini, kuda lebih dulu mencoba kotak tujuan yang memiliki langkah lanjutan paling sedikit. Jika buntu, program mundur (backtrack) dan mencoba kemungkinan lain.

### Cara menjalankan
```bash
python KnightsTourA.py
```
### Input
1. Ukuran papan (5 sampai 12, bawaan 8x8) melalui kolom Ukuran papan
2. Posisi awal kuda, dipilih dengan klik pada kotak di papan
3. Kecepatan animasi melalui slider Kecepatan
4. Nomor langkah, dapat ditampilkan atau disembunyikan melalui checkbox
5. Tombol Jalankan (animasi) atau Tampilkan langsung untuk memulai pencarian rute

## Output
- Rute perjalanan kuda digambar sebagai garis pada papan, disertai nomor urut langkah
- Informasi kotak awal, kotak akhir, dan jenis tour (open tour, atau kebetulan juga closed tour)
- Peringatan jika kombinasi ukuran papan dan kotak awal tidak memiliki solusi (misalnya papan ganjil yang dimulai dari kotak "berwarna berbeda" dari pojok)
- Rute dapat disimpan ke file teks lewat tombol Simpan rute

## Knight Tour B
### Cara menjalankan
```bash
python KnightsTourB.py
```
### Input
1. Pilih ukuran papan yang diinginkan dengan mengubah bagian "Ukuran Papan", Dimulai dari 6 hingga 12, hanya genap
2. Pilih Lokasi awal _Knight_ untuk memulai
3. Pilih `Jalankan` untuk memulai tour-nya jika ingin melihat animasi langkah per langkah
4. Pilih `Tampilkan Langsung` untuk memperlihatkan hasil tour knight tersebut tanpa animasi
5. Nomor Langkah bisa dinonaktifkan melalui checkbox `Nomor Langkah`
## Output
- Rute _Knight_ dari posisi awal hingga posisi akhir dengan seluruh kotak dikunjungi
- Jumlah percobaan untuk menemukan rute hingga akhir
- Hasil bisa disimpan melalui `Simpan Rute`
- Garis yang menunjukkan jalur serang (langkah dari kotak akhir hingga kotak awal)
