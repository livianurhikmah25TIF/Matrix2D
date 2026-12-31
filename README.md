# MATRIX 2D: Simulator Transformasi Geometri 2D

## Menjalankan
    pip install -r requirements.txt
    streamlit run app.py

## Algoritma inti manual
Perkalian matriks (`kali`), determinan (`determinan`), Gauss-Jordan (`rref`), dan eigen 2x2 (`eigen`).

## Konsep
Fitur utama: dasar matriks, determinan, transformasi linier.
Modul eksplorasi: OBE, SPL, ruang vektor, eigen.

## Kasus uji (pilih Transformasi "Kustom")
| Matriks [a b; c d] | det | rank | b | Hasil SPL | Eigen |
|---|---|---|---|---|---|
| [2 1; 1 2] | 3 | 2 | (3, 3) | (1, 1) | 3 dan 1 |
| [1 1; 2 2] | 0 | 1 | (2, 4) | tak hingga | 3 dan 0 |
| [1 1; 2 2] | 0 | 1 | (2, 5) | tidak ada | 3 dan 0 |
| [0 -1; 1 0] | 1 | 2 | (0, 1) | (1, 0) | kompleks |
