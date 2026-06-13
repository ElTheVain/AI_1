from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer, util

app = FastAPI()

# Mencegah error CORS agar file HTML bisa mengakses API Python ini
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Di production, batasi hanya ke domain website-mu
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 1. Load Model AI (Akan diunduh otomatis saat pertama kali dijalankan)
# Model ini sangat ringan, cepat, dan bagus untuk mencari kemiripan teks biasa
model = SentenceTransformer('all-MiniLM-L6-v2')

# 2. Database Buku Sederhana (Bisa kamu ganti atau perluas nantinya)
books_database = [
    {
        "title": "Sherlock Holmes: Study in Scarlet", 
        "author": "Sir Arthur Conan Doyle", 
        "desc": "Kisah detektif brilian memecahkan misteri pembunuhan tragis di London menggunakan deduksi logika yang tajam dengan latar kota kelam penuh misteri."
    },
    {
        "title": "Murder on the Orient Express", 
        "author": "Agatha Christie", 
        "desc": "Detektif terkenal Hercule Poirot harus menyelidiki pembunuhan misterius di atas kereta mewah yang terjebak badai salju, di mana semua penumpang menjadi tersangka."
    },
    {
        "title": "The Da Vinci Code", 
        "author": "Dan Brown", 
        "desc": "Seorang ahli simbologi terjebak dalam konspirasi besar setelah penemuan mayat di Museum Louvre, membawanya memecahkan kode-kode rahasia sejarah gereja."
    },
    {
        "title": "Bumi", 
        "author": "Tere Liye", 
        "desc": "Petualangan tiga remaja biasa yang ternyata memiliki kekuatan luar biasa dan membuka gerbang menuju dunia paralel yang penuh dengan teknologi canggih dan rahasia."
    },
    {
        "title": "Laskar Pelangi", 
        "author": "Andrea Hirata", 
        "desc": "Kisah perjuangan sebelas anak dari keluarga miskin di Belitung yang penuh semangat untuk bersekolah dan mengejar mimpi di tengah keterbatasan fasilitas."
    },
    {
        "title": "The Hobbit", 
        "author": "J.R.R. Tolkien", 
        "desc": "Perjalanan epik Bilbo Baggins bersama sekelompok kurcaci untuk merebut kembali kerajaan bawah gunung dan harta karun mereka yang dikuasai oleh naga kejam bernama Smaug."
    },
    {
        "title": "Gadis Kretek", 
        "author": "Ratih Kumala", 
        "desc": "Sebuah pencarian romantis yang mengungkap sejarah industri kretek di Indonesia, jalinan cinta segitiga, dan rahasia keluarga yang terkubur selama puluhan tahun."
    },
    # --- KELAS 10 (Mata Pelajaran Umum) ---
    {
        "title": "Bahasa Indonesia untuk SMA Kelas X",
        "author": "Tim Kurikulum Bahasa",
        "desc": "Pengantar keterampilan berbahasa, tata tulis, apresiasi sastra, dan analisis teks untuk membangun literasi kritis siswa kelas X."
    },
    {
        "title": "Bahasa Inggris untuk SMA Kelas X",
        "author": "Tim Pengajaran Bahasa",
        "desc": "Dasar-dasar reading, writing, listening, dan speaking dengan konteks sosial serta kosakata akademik untuk tingkat menengah."
    },
    {
        "title": "Matematika Wajib SMA Kelas X",
        "author": "R. Hidayat, dkk.",
        "desc": "Konsep dasar aljabar, fungsi, persamaan, peluang, dan statistika sederhana yang menjadi fondasi matematika SMA."
    },
    {
        "title": "Ilmu Pengetahuan Alam Terpadu (IPA) SMA Kelas X",
        "author": "Dr. S. Hartono, dkk.",
        "desc": "Pendekatan interdisipliner menggabungkan biologi, kimia, dan fisika dasar dengan eksperimen dan aplikasi lingkungan."
    },
    {
        "title": "Ilmu Pengetahuan Sosial Terpadu (IPS) SMA Kelas X",
        "author": "M. Rachman, dkk.",
        "desc": "Perkenalan sejarah, ekonomi dasar, geografi, dan sosiologi untuk memahami dinamika sosial dan geografis."
    },
    {
        "title": "Pendidikan Pancasila dan Kewarganegaraan (PPKn) Kelas X",
        "author": "Tedi Kholiludin, dkk.",
        "desc": "Internalisasi nilai Pancasila, konstitusi, hak dan kewajiban warga negara, serta kehidupan berbangsa dan bernegara."
    },
    {
        "title": "Pendidikan Agama untuk SMA Kelas X",
        "author": "Tim Agama Sekolah",
        "desc": "Pembelajaran nilai-nilai keagamaan, etika, dan praktik ibadah serta penghormatan antarumat beragama."
    },
    {
        "title": "Seni Budaya SMA Kelas X",
        "author": "Nina Kartika",
        "desc": "Dasar-dasar seni rupa, musik, tari, dan apresiasi budaya lokal untuk mengembangkan kreativitas siswa."
    },
    {
        "title": "Pendidikan Jasmani, Olahraga, dan Kesehatan (PJOK) Kelas X",
        "author": "Dedi Kusuma",
        "desc": "Keterampilan motorik, kebugaran, permainan beregu, serta pengetahuan kesehatan dasar dan gaya hidup sehat."
    },
    {
        "title": "Prakarya dan Kewirausahaan Kelas X",
        "author": "Siti Rahmawati",
        "desc": "Proyek prakarya, keterampilan kerajinan, dan konsep wirausaha sederhana untuk mendorong kreativitas dan kemandirian."
    },
    {
        "title": "Informatika Dasar untuk SMA Kelas X",
        "author": "Iono Joko Purwanto, dkk.",
        "desc": "Pengantar berpikir komputasional, algoritma sederhana, pengenalan pemrograman, dan etika digital."
    },

    # (Asli) Entri lama — dipertahankan agar tidak terhapus
    {
        "title": "Ilmu Pengetahuan Alam (IPA) SMA Kelas X",
        "author": "Ayuk Ratna Puspaningsih, dkk.",
        "desc": "Buku teks utama yang memadukan konsep dasar Fisika, Kimia, dan Biologi dalam pendekatan interdisipliner untuk memahami fenomena alam dan isu lingkungan global."
    },
    {
        "title": "Ilmu Pengetahuan Sosial (IPS) SMA Kelas X",
        "author": "Sari Oktafiana, dkk.",
        "desc": "Menggabungkan perspektif Sejarah, Sosiologi, Ekonomi, dan Geografi untuk membangun kemampuan analisis kritis siswa terhadap dinamika masyarakat."
    },

    # --- KELAS 11 (Kelompok Umum & Pilihan) ---
    {
        "title": "Matematika Peminatan (MIPA) SMA Kelas XI",
        "author": "Dickhi Susanto, dkk.",
        "desc": "Pembahasan fungsi, trigonometri lanjutan, konsep limit dasar, matriks, dan penerapan matematika dalam pemodelan."
    },
    {
        "title": "Fisika SMA Kelas XI",
        "author": "Marianna Magdalena Radjawane, dkk.",
        "desc": "Kinematika, dinamika, usaha dan energi, serta konsep fluida dan gelombang yang diperkuat dengan percobaan laboratorium."
    },
    {
        "title": "Kimia SMA Kelas XI",
        "author": "Galuh Yuliani, dkk.",
        "desc": "Struktur atom, ikatan kimia, stoikiometri, larutan, dan reaksi dasar yang disertai aplikasi laboratorium."
    },
    {
        "title": "Biologi SMA Kelas XI",
        "author": "Shilviana Dewi, dkk.",
        "desc": "Keanekaragaman hayati, anatomi tumbuhan dan hewan, serta konsep ekosistem dan genetika dasar."
    },
    {
        "title": "Ekonomi SMA Kelas XI",
        "author": "Yeni Fitriyani, dkk.",
        "desc": "Konsep mikro dan makro dasar, permintaan-penawaran, pasar, serta pengantar kebijakan ekonomi dan pembangunan."
    },
    {
        "title": "Geografi SMA Kelas XI",
        "author": "Budi Handoyo, dkk.",
        "desc": "Analisis tata ruang, proses geomorfologi, iklim, dan pemanfaatan sumber daya alam serta pengenalan SIG."
    },
    {
        "title": "Sejarah SMA Kelas XI",
        "author": "R. Suryono",
        "desc": "Perkembangan sejarah nasional dan dunia pada periode modern awal hingga dampaknya pada masyarakat kontemporer."
    },
    {
        "title": "Sosiologi SMA Kelas XI",
        "author": "Ayu Lestari",
        "desc": "Struktur sosial, lembaga sosial, dan perubahan sosial yang membantu siswa memahami dinamika masyarakat."
    },
    {
        "title": "Informatika Lanjutan SMA Kelas XI",
        "author": "Andi Prasetyo",
        "desc": "Pemrograman dasar lebih lanjut, pengolahan data, dasar-dasar basis data, dan keamanan informasi."
    },

    # (Asli) Entri lama untuk Kelas XI yang dipertahankan
    {
        "title": "Antropologi untuk SMA/MA Kelas XI",
        "author": "Okta Hadi Nurcahyono",
        "desc": "Mata pelajaran kelompok pilihan bahasa dan budaya yang mengeksplorasi konsep dasar antropologi, diferensiasi sosial, serta keragaman budaya Indonesia."
    },

    # --- KELAS 12 (Kelompok Umum & Pilihan) ---
    {
        "title": "Matematika Peminatan SMA Kelas XII",
        "author": "Tim Matematika Peminatan",
        "desc": "Materi lanjutan termasuk kalkulus dasar, transformasi, dan aplikasi matematika untuk pemodelan masalah nyata."
    },
    {
        "title": "Fisika SMA Kelas XII",
        "author": "S. Rahman, dkk.",
        "desc": "Listrik dan magnet, optika, gelombang, dan pengantar fisika modern disertai eksperimen dan analisis data."
    },
    {
        "title": "Kimia SMA Kelas XII",
        "author": "Nia Kusuma, dkk.",
        "desc": "Kinetika reaksi, kesetimbangan kimia, elektrokimia, dan kimia organik dasar beserta praktik laboratorium."
    },
    {
        "title": "Kimia untuk SMA/MA Kelas XII",
        "author": "Galuh Yuliani, dkk.",
        "desc": "Membahas sifat koligatif larutan, elektrokimia, kimia unsur, serta pengenalan senyawa karbon dan makromolekul secara komprehensif."
    },
    {
        "title": "Biologi untuk SMA/MA Kelas XII",
        "author": "Shilviana Dewi, dkk.",
        "desc": "Materi pilihan MIPA Kelas XII yang fokus pada metabolisme sel, genetika, pola-pola hereditas, evolusi, serta inovasi bioteknologi masa kini."
    },
    {
        "title": "Biologi SMA Kelas XII",
        "author": "Lusi Marlina, dkk.",
        "desc": "Genetika lanjutan, bioteknologi, fisiologi organisme, dan isu-isu etika dalam ilmu kehidupan modern."
    },
    {
        "title": "Ekonomi SMA Kelas XII",
        "author": "Dewi Kartika, dkk.",
        "desc": "Analisis ekonomi makro, pembangunan, kebijakan fiskal dan moneter, serta studi kasus ekonomi nasional."
    },
    {
        "title": "Geografi SMA Kelas XII",
        "author": "Budi Handoyo",
        "desc": "Perencanaan wilayah, sumber daya, bencana alam, dan penerapan SIG untuk analisis spasial lanjutan."
    },
    {
        "title": "Sejarah SMA Kelas XII",
        "author": "Maria Ulfa",
        "desc": "Kajian peristiwa sejarah kontemporer, hubungan internasional, dan pengaruhnya terhadap identitas nasional.",
    },
    {
        "title": "Sosiologi SMA Kelas XII",
        "author": "Joan Hesti Gita Purwasih, dkk.",
        "desc": "Analisis perubahan sosial, stratifikasi, dan kebijakan sosial untuk mengatasi ketimpangan layanan."
    },
    {
        "title": "Bahasa Indonesia untuk SMA Kelas XII",
        "author": "Bambang Trimansyah",
        "desc": "Pengembangan keterampilan menulis ilmiah, kritik sastra, dan retorika untuk persiapan akademik lanjut."
    },
    {
        "title": "Bahasa Inggris untuk SMA Kelas XII",
        "author": "Emi Emilia, dkk.",
        "desc": "Kemampuan bahasa tingkat lanjut: esai akademik, debat, analisis wacana, dan persiapan komunikasi internasional."
    },
    {
        "title": "Informatika SMA Kelas XII",
        "author": "Andi Prasetyo",
        "desc": "Proyek pengembangan perangkat lunak sederhana, konsep jaringan, algoritma lanjutan, dan etika teknologi."
    },
    {
        "title": "Seni Budaya & Kewirausahaan Kreatif Kelas XII",
        "author": "Nina Kartika",
        "desc": "Penerapan seni dalam proyek kewirausahaan kreatif, portofolio, dan persiapan kompetisi seni serta pameran."
    }
]

# 3. Ubah semua deskripsi buku menjadi Vektor (Embedding) saat server dinyalakan
book_descriptions = [book['desc'] for book in books_database]
book_embeddings = model.encode(book_descriptions, convert_to_tensor=True)


# Schema untuk data input dari frontend
class SearchQuery(BaseModel):
    text: str

# 4. Membuat Endpoint API untuk Rekomendasi
@app.post("/recommend")
def get_recommendation(query: SearchQuery):
    # Ubah input user menjadi vektor
    user_embedding = model.encode(query.text, convert_to_tensor=True)
    
    # Hitung nilai kemiripan (Cosine Similarity) antara input user dengan semua buku
    cosine_scores = util.cos_sim(user_embedding, book_embeddings)[0]
    
    # Urutkan dari nilai tertinggi ke terendah
    top_results = cosine_scores.argsort(descending=True)
    
    rekomendasi = []
    # Ambil 3 hasil teratas
    for idx in top_results[:3]:
        score = cosine_scores[idx].item()
        
        # Masukkan data buku disertai persentase kemiripannya
        buku = books_database[idx].copy()
        buku["match"] = f"{int(score * 100)}%"
        rekomendasi.append(buku)
        
    return {"results": rekomendasi}