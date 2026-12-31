import matplotlib.pyplot as plt
import streamlit as st

EPS = 1e-9

# ---------- Algoritma inti (ditulis manual) ----------
def kali(A, B):
    """Perkalian matriks: C[i][j] = jumlah A[i][k] * B[k][j]."""
    return [[sum(A[i][k] * B[k][j] for k in range(len(B)))
             for j in range(len(B[0]))] for i in range(len(A))]

def tambah(A, B):
    return [[a + b for a, b in zip(x, y)] for x, y in zip(A, B)]

def skalar(k, A):
    return [[k * a for a in x] for x in A]

def transpose(A):
    return [list(kolom) for kolom in zip(*A)]

def determinan(A):
    return A[0][0] * A[1][1] - A[0][1] * A[1][0]

def rref(M, n_kolom=2):
    """Gauss-Jordan. Mengembalikan (hasil, langkah, rank)."""
    M = [list(map(float, baris)) for baris in M]
    langkah, r = [], 0
    def catat(teks):
        langkah.append((teks, [baris[:] for baris in M]))
    for c in range(n_kolom):
        if r == len(M):
            break
        p = max(range(r, len(M)), key=lambda i: abs(M[i][c]))
        if abs(M[p][c]) < EPS:
            continue
        if p != r:
            M[r], M[p] = M[p], M[r]
            catat(f"Tukar B{r+1} dengan B{p+1}")
        pivot = M[r][c]
        M[r] = [v / pivot for v in M[r]]
        catat(f"B{r+1} dibagi {bersih(pivot)}")
        for i in range(len(M)):
            f = M[i][c]
            if i != r and abs(f) > EPS:
                M[i] = [a - f * b for a, b in zip(M[i], M[r])]
                catat(f"B{i+1} - ({bersih(f)}) x B{r+1}")
        r += 1
    return M, langkah, r

def selesaikan_spl(A, b):
    """Menyelesaikan Ax = b dengan Gauss-Jordan."""
    M, langkah, r = rref([A[0] + [b[0]], A[1] + [b[1]]])
    tidak_ada = any(abs(x[0]) < EPS and abs(x[1]) < EPS and abs(x[2]) > EPS
                    for x in M)
    if tidak_ada:
        return "tidak ada", None, langkah
    if r < 2:
        return "tak hingga", None, langkah
    return "tunggal", [M[0][2], M[1][2]], langkah

def eigen(A):
    """Akar persamaan karakteristik: l^2 - tr(A) l + det(A) = 0."""
    (a, b), (c, d) = A
    tr = a + d
    D = tr ** 2 - 4 * determinan(A)
    if D < -EPS:
        return []  # eigen kompleks
    akar = max(D, 0) ** 0.5
    nilai = [(tr + akar) / 2]
    if akar > 1e-6:
        nilai.append((tr - akar) / 2)
    pasangan = []
    for l in nilai:
        if abs(b) > EPS:
            vektor = [(b, l - a)]
        elif abs(c) > EPS:
            vektor = [(l - d, c)]
        elif abs(a - d) < EPS:
            vektor = [(1, 0), (0, 1)]
        else:
            vektor = [(1, 0) if abs(a - l) < EPS else (0, 1)]
        for x, y in vektor:
            n = (x * x + y * y) ** 0.5
            pasangan.append((l, [x / n, y / n]))
    return pasangan

# ---------- Alat bantu tampilan ----------
def bersih(x):
    x = round(float(x), 4)
    return 0.0 if x == 0 else x

def tampil(judul, M):
    st.write(judul)
    st.table({f"k{j+1}": [bersih(b[j]) for b in M] for j in range(len(M[0]))})

def luas(P):
    x, y = P
    return abs(sum(x[i] * y[i-1] - x[i-1] * y[i] for i in range(len(x)))) / 2

def gambar(ax, P, warna, judul, batas):
    ax.fill(P[0] + P[0][:1], P[1] + P[1][:1], alpha=0.2, color=warna)
    ax.plot(P[0] + P[0][:1], P[1] + P[1][:1], "o-", color=warna)
    ax.set_title(judul)
    ax.set_xlim(-batas, batas)
    ax.set_ylim(-batas, batas)
    ax.set_aspect("equal")
    ax.grid(True)
    ax.axhline(0, color="gray", lw=1)
    ax.axvline(0, color="gray", lw=1)

def panah(ax, v, warna, label):
    ax.quiver(0, 0, v[0], v[1], angles="xy", scale_units="xy", scale=1,
              color=warna, label=label)

# ---------- Input ----------
st.set_page_config(page_title="MATRIX 2D", layout="wide")
st.title("MATRIX 2D")
st.write("Simulator Transformasi Geometri 2D")

BANGUN = {
    "Segitiga": [(0, 0), (2, 0), (1, 2)],
    "Persegi": [(0, 0), (2, 0), (2, 2), (0, 2)],
    "Huruf F": [(0, 0), (0.5, 0), (0.5, 1.2), (1.5, 1.2), (1.5, 1.7),
                (0.5, 1.7), (0.5, 2.3), (2, 2.3), (2, 3), (0, 3)],
}

with st.sidebar:
    st.button("Reset", on_click=st.session_state.clear)
    bentuk = st.selectbox("Bangun datar", list(BANGUN) + ["Titik kustom"], key="bentuk")
    if bentuk == "Titik kustom":
        teks = st.text_input("Titik x,y dipisah titik koma", "0,0; 3,0; 1,2", key="titik")
        try:
            titik = [tuple(float(v) for v in t.split(",")) for t in teks.split(";") if t.strip()]
            if not titik or any(len(t) != 2 for t in titik):
                raise ValueError
        except ValueError:
            st.error("Format salah. Contoh: 0,0; 3,0; 1,2")
            st.stop()
    else:
        titik = BANGUN[bentuk]

    jenis = st.selectbox("Transformasi", ["Scaling", "Rotasi", "Refleksi", "Shearing", "Kustom"], key="jenis")
    if jenis == "Scaling":
        sx = st.number_input("Skala x", value=2.0, key="sx")
        sy = st.number_input("Skala y", value=2.0, key="sy")
        A = [[sx, 0], [0, sy]]
    elif jenis == "Rotasi":
        import math
        t = math.radians(st.slider("Sudut (derajat)", 0, 360, 90, key="sudut"))
        A = [[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]]
    elif jenis == "Refleksi":
        sumbu = st.radio("Terhadap", ["Sumbu X", "Sumbu Y", "Garis y = x"], key="sumbu")
        A = {"Sumbu X": [[1, 0], [0, -1]], "Sumbu Y": [[-1, 0], [0, 1]],
             "Garis y = x": [[0, 1], [1, 0]]}[sumbu]
    elif jenis == "Shearing":
        k = st.number_input("Faktor shear", value=1.0, key="k")
        A = [[1, k], [0, 1]]
    else:
        kiri, kanan = st.columns(2)
        A = [[kiri.number_input("a", value=2.0), kanan.number_input("b", value=1.0)],
             [kiri.number_input("c", value=1.0), kanan.number_input("d", value=2.0)]]

P = transpose(titik)          # matriks koordinat 2 x n
Q = kali(A, P)                # hasil transformasi
det = determinan(A)
batas = max(abs(v) for baris in P + Q for v in baris) + 1

tabs = st.tabs(["Transformasi", "Operasi matriks", "Determinan", "OBE dan rank",
                "SPL (titik asal)", "Ruang vektor", "Eigen"])

with tabs[0]:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5))
    gambar(ax1, P, "tab:blue", "Sebelum", batas)
    gambar(ax2, Q, "tab:red", "Sesudah", batas)
    st.pyplot(fig)
    tampil("Matriks transformasi A", A)
    tampil("Koordinat awal P (baris 1 = x, baris 2 = y)", P)
    tampil("Hasil Q = A x P", Q)

with tabs[1]:
    st.write(f"Ordo P: 2 x {len(titik)}. Elemen p(1,1) = {bersih(P[0][0])}")
    tampil("Transpose P", transpose(P))
    s = st.number_input("Skalar", value=2.0, key="skalar")
    tampil("Skalar x P", skalar(s, P))
    gx = st.number_input("Geser x", value=1.0, key="gx")
    gy = st.number_input("Geser y", value=1.0, key="gy")
    tampil("Penjumlahan Q + matriks geser", tambah(Q, [[gx] * len(titik), [gy] * len(titik)]))
    st.caption("Pergeseran (translasi) bukan transformasi linier karena titik asal ikut berpindah.")

with tabs[2]:
    st.latex(r"\det(A)=ad-bc")
    st.metric("det(A)", bersih(det))
    st.write(f"Faktor skala luas |det(A)| = {bersih(abs(det))}")
    st.write(f"Luas awal = {bersih(luas(P))}, luas hasil = {bersih(luas(Q))}")
    if abs(det) < EPS:
        st.warning("det = 0: matriks singular, bangun kolaps menjadi garis atau titik.")
    elif det < 0:
        st.info("det < 0: orientasi terbalik (tercermin).")
    else:
        st.info("det > 0: orientasi tetap.")

with tabs[3]:
    R, langkah, rank = rref(A)
    tampil("Matriks awal", A)
    for teks, M in langkah:
        tampil(teks, M)
    tampil("Bentuk eselon baris tereduksi", R)
    arti = {2: "bidang (2 dimensi)", 1: "garis (1 dimensi)", 0: "titik (0 dimensi)"}
    st.success(f"Rank = {rank}, hasil transformasi seluruh bidang berupa {arti[rank]}.")

with tabs[4]:
    st.write("Cari titik asal x dari koordinat hasil b, dengan A x = b.")
    b1 = st.number_input("b1 (x hasil)", value=2.0, key="b1")
    b2 = st.number_input("b2 (y hasil)", value=2.0, key="b2")
    status, x, langkah = selesaikan_spl(A, [b1, b2])
    for teks, M in langkah:
        tampil(teks, M)
    if status == "tunggal":
        st.success(f"Solusi tunggal: titik asal = ({bersih(x[0])}, {bersih(x[1])})")
        tampil("Pemeriksaan A x", kali(A, [[x[0]], [x[1]]]))
    elif status == "tak hingga":
        st.warning("Tak hingga banyak solusi.")
    else:
        st.error("Tidak ada solusi.")

with tabs[5]:
    u = st.number_input("Koefisien e1", value=2.0, key="u")
    v = st.number_input("Koefisien e2", value=1.0, key="v")
    Ae1, Ae2 = [A[0][0], A[1][0]], [A[0][1], A[1][1]]
    w = tambah(skalar(u, [[Ae1[0]], [Ae1[1]]]), skalar(v, [[Ae2[0]], [Ae2[1]]]))
    lim = max(1, *map(abs, Ae1 + Ae2 + [w[0][0], w[1][0]])) + 1
    fig, ax = plt.subplots()
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_aspect("equal")
    ax.grid(True)
    for vek, warna, label in [((1, 0), "tab:blue", "e1"), ((0, 1), "tab:green", "e2"),
                              (Ae1, "tab:red", "A e1"), (Ae2, "tab:orange", "A e2")]:
        panah(ax, vek, warna, label)
    ax.legend()
    st.pyplot(fig, width="content")
    st.write(f"Kombinasi linier: {u} (A e1) + {v} (A e2) = ({bersih(w[0][0])}, {bersih(w[1][0])})")
    if rank == 2:
        st.success("A e1 dan A e2 bebas linier, span-nya seluruh bidang R².")
    else:
        st.warning(f"A e1 dan A e2 bergantung linier, dimensi span = {rank}.")

with tabs[6]:
    st.latex(r"\lambda^2-(a+d)\lambda+\det(A)=0")
    hasil = eigen(A)
    if not hasil:
        st.info("Nilai eigen kompleks: tidak ada arah garis yang tetap di bidang nyata.")
    for n, (l, v) in enumerate(hasil, 1):
        Av = kali(A, [[v[0]], [v[1]]])
        lv = [l * v[0], l * v[1]]
        st.write(f"λ{n} = {bersih(l)}, v{n} = ({bersih(v[0])}, {bersih(v[1])})")
        st.write(f"A v = ({bersih(Av[0][0])}, {bersih(Av[1][0])}), "
                 f"λ v = ({bersih(lv[0])}, {bersih(lv[1])})")
        lim = max(1, abs(l)) + 0.5
        fig, ax = plt.subplots()
        ax.set_xlim(-lim, lim)
        ax.set_ylim(-lim, lim)
        ax.set_aspect("equal")
        ax.grid(True)
        panah(ax, (Av[0][0], Av[1][0]), "tab:red", "A v")
        panah(ax, v, "tab:blue", "v")
        ax.legend()
        st.pyplot(fig, width="content")
plt.close("all")
