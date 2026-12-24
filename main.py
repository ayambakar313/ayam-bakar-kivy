from kivy.config import Config
Config.set("graphics", "width", "400")
Config.set("graphics", "height", "620")

import json, os, hashlib, webbrowser, shutil
from datetime import datetime
from urllib.parse import quote
from kivy.app import App
from kivy.core.clipboard import Clipboard
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.relativelayout import RelativeLayout
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.popup import Popup
from kivy.uix.filechooser import FileChooserListView
from kivy.uix.image import Image as KivyImage
from kivy.graphics import Color, RoundedRectangle, Ellipse, Line
from kivy.utils import get_color_from_hex

ORANGE = get_color_from_hex("#F97316")
MERAH = get_color_from_hex("#DC2626")
MERAH_TUA = get_color_from_hex("#E11D12")
KUNING = get_color_from_hex("#FDE047")
HIJAU = get_color_from_hex("#22C55E")
ABU_TOMBOL = get_color_from_hex("#6B7280")
BIRU_MUDA = get_color_from_hex("#EFF6FF")
DARK = get_color_from_hex("#1F2937")
GRAY = get_color_from_hex("#6B7280")
BG = get_color_from_hex("#FFFFFF")
KOLOM = get_color_from_hex("#FFEDD5")
NOMOR_DANA = "0851-8790-5247"
ADMIN_WA = "085187905247"
ADMIN_SANDI = "admin313"
FILE_AKUN = "pelanggan.json"
FILE_PESANAN = "pesanan.json"
FILE_ULASAN = "ulasan.json"
FILE_MENU = "menu.json"
FONT_EMOT = r"C:\Windows\Fonts\seguiemj.ttf"
if not os.path.exists(FONT_EMOT):
    FONT_EMOT = "Roboto"
FOTO_LOGO = "logo.jpg" if os.path.exists("logo.jpg") else "ayam1.jpg"

MENU = [
    ("Ayam Bakar 1 Ekor", "1 Ekor Utuh + Sambal + Lalapan", 75000, "ayam1.jpg"),
    ("Paket Komplit", "Ayam Bakar + Nasi + Sambal+ Lalapan", 25000, "paket.jpg"),
    ("Ayam Bakar Per Potong", "1 Potong Ayam Bakar + Sambal", 18000, "ayam-potong.jpg"),
    ("Nasi Putih", "Nasi Putih Hangat", 7000, "nasi.jpg"),
    ("Sambal Terasi", "Sambal Terasi Pedas", 5000, "sambal.jpg"),
    ("Es Teh Manis", "Es Teh Manis Segar", 5000, "esteh.jpg"),
]
if os.path.exists(FILE_MENU):
    with open(FILE_MENU, encoding="utf-8") as f:
        MENU = [tuple(x) for x in json.load(f)]
HARGA = {n: h for n, d, h, f in MENU}

import urllib.request, urllib.error
SERVER = "https://ayam-bakar-server-production.up.railway.app"
MENU_ID = {"Ayam Bakar 1 Ekor": 1, "Paket Komplit": 2, "Ayam Bakar Per Potong": 3,
           "Nasi Putih": 4, "Sambal Terasi": 5, "Es Teh Manis": 6}

def api_post(jalur, data):
    req = urllib.request.Request(SERVER + jalur, data=json.dumps(data).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read()), None
    except urllib.error.HTTPError as e:
        try:
            return None, json.loads(e.read()).get("detail", "Gagal")
        except Exception:
            return None, "Gagal terhubung ke server"
    except Exception:
        return None, "Server tidak jalan, nyalakan server.py dulu"

def api_get(jalur):
    try:
        with urllib.request.urlopen(SERVER + jalur, timeout=10) as r:
            return json.loads(r.read())
    except Exception:
        return None

def rupiah(n):
    return "Rp " + f"{n:,}".replace(",", ".")

def teks_label(teks, warna=DARK, ukuran=15, tebal=False, lebar=360, tinggi=30, rata="left"):
    lbl = Label(text=f"[b]{teks}[/b]" if tebal else teks, markup=True,
                color=warna, font_size=ukuran, halign=rata, valign="middle",
                size_hint_y=None, height=tinggi)
    lbl.bind(width=lambda w, v: setattr(w, "text_size", (v, tinggi)))
    return lbl

def daftar_kosong(spacing=6):
    grid = GridLayout(cols=1, spacing=spacing, size_hint_y=None)
    grid.bind(minimum_height=grid.setter("height"))
    return grid

def kolom_input(petunjuk, sandi=False):
    return TextInput(hint_text=petunjuk, multiline=False, password=sandi,
                     size_hint_y=None, height=48, padding=[12, 13],
                     background_normal="", background_active="",
                     background_color=KOLOM,
                     foreground_color=DARK, hint_text_color=GRAY, font_size=15)

def pilihan(awal, daftar):
    sp = Spinner(text=awal, values=daftar, size_hint_y=None, height=48,
                 background_normal="", background_color=KOLOM, color=DARK,
                 font_size=15, halign="left", valign="middle", padding=[12, 0])
    sp.bind(size=lambda w, v: setattr(w, "text_size", (v[0] - 24, v[1])))
    return sp

def muat_json(file, bawaan):
    if os.path.exists(file):
        with open(file, encoding="utf-8") as f:
            return json.load(f)
    return bawaan

def simpan_json(file, data):
    with open(file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def hash_sandi(sandi):
    return hashlib.sha256(sandi.encode()).hexdigest()

def kartu_putih(tinggi):
    kartu = BoxLayout(orientation="vertical", size_hint_y=None, height=tinggi, padding=14, spacing=2)
    with kartu.canvas.before:
        Color(*KOLOM)
        bg = RoundedRectangle(radius=[16])
    kartu.bind(pos=lambda w, v, bg=bg: setattr(bg, "pos", v),
               size=lambda w, v, bg=bg: setattr(bg, "size", v))
    return kartu

class Card(BoxLayout):
    def __init__(self, nama, desc, harga, foto, app, **kw):
        super().__init__(orientation="vertical", size_hint_y=None, height=372, padding=0, spacing=4, **kw)
        with self.canvas.before:
            Color(1, 1, 1, 1)
            self.bg = RoundedRectangle(radius=[20])
        self.bind(pos=self._upd, size=self._upd)
        area = RelativeLayout(size_hint_y=None, height=180)
        if not os.path.exists(foto):
            foto = "ayam1.jpg"
        if os.path.exists(foto):
            area.add_widget(KivyImage(source=foto, allow_stretch=True, keep_ratio=False,
                                      size_hint=(1, 1), pos_hint={"x": 0, "y": 0}))
        else:
            kosong = Label(text="[b]AYAM BAKAR 313[/b]", markup=True, color=(1,1,1,1),
                           font_size=22, size_hint=(1, 1), pos_hint={"x": 0, "y": 0})
            with kosong.canvas.before:
                Color(*ORANGE)
                kosong.bg = RoundedRectangle(pos=(0, 0), radius=[20, 20, 0, 0])
            kosong.bind(size=lambda w, v: setattr(w.bg, "size", v))
            area.add_widget(kosong)
        self.add_widget(area)
        isi = BoxLayout(orientation="vertical", padding=[16, 4, 16, 14], spacing=2)
        isi.add_widget(teks_label(nama, DARK, 21, True, 336, 32))
        baris_bintang = BoxLayout(size_hint_y=None, height=28, spacing=6)
        bintang = Label(text="⭐⭐⭐⭐⭐", font_name=FONT_EMOT, font_size=14,
                        halign="left", valign="middle",
                        size_hint=(None, None), size=(108, 28))
        bintang.text_size = bintang.size
        baris_bintang.add_widget(bintang)
        baris_bintang.add_widget(teks_label("4.9 • Ayam Bakar • 15-25 mnt", GRAY, 14, False, 220, 28))
        isi.add_widget(baris_bintang)
        isi.add_widget(teks_label(desc, DARK, 15, False, 336, 28))
        baris = BoxLayout(size_hint_y=None, height=52, spacing=8)
        baris.add_widget(teks_label(rupiah(harga), MERAH, 21, True, 140, 52))
        kurang = Button(text="-", size_hint=(None, None), size=(52, 52),
                        background_normal="", background_color=ORANGE, font_size=22, bold=True)
        self.jumlah = Label(text=str(app.keranjang.get(nama, 0)), color=DARK, bold=True,
                            font_size=17, size_hint_x=None, width=26)
        tambah = Button(text="+ Tambah", size_hint=(None, None), size=(104, 52),
                        background_normal="", background_color=ORANGE, font_size=15, bold=True)
        kurang.bind(on_release=lambda x: app.ubah(nama, -1))
        tambah.bind(on_release=lambda x: app.ubah(nama, 1))
        baris.add_widget(kurang); baris.add_widget(self.jumlah); baris.add_widget(tambah)
        isi.add_widget(baris)
        self.add_widget(isi)
        app.label_jumlah.setdefault(nama, []).append(self.jumlah)
    def _upd(self, *a):
        self.bg.pos = self.pos; self.bg.size = self.size

class KartuPesanan(BoxLayout):
    def __init__(self, p, **kw):
        super().__init__(orientation="vertical", size_hint_y=None, height=168, padding=16, spacing=2, **kw)
        with self.canvas.before:
            Color(1, 1, 1, 1)
            self.bg = RoundedRectangle(radius=[18])
        self.bind(pos=self._upd, size=self._upd)
        self.add_widget(teks_label(f"#{p.get('id', '-')} - {p['nama']}", DARK, 17, True, 328, 30))
        self.add_widget(teks_label(p.get("tanggal", "-"), DARK, 15, False, 328, 28))
        self.add_widget(teks_label(p.get("isi", ""), GRAY, 13, False, 328, 28))
        self.add_widget(teks_label(f"Total: {rupiah(p['total'])}", DARK, 15, False, 328, 28))
        self.add_widget(teks_label(f"Status: [b]{p.get('status', 'BARU')}[/b]", DARK, 15, False, 328, 28))
        self.add_widget(teks_label(f"Pembayaran: [b]{p.get('pembayaran', 'BELUM LUNAS')}[/b]", DARK, 15, False, 328, 28))
    def _upd(self, *a):
        self.bg.pos = self.pos; self.bg.size = self.size

class FotoBulat(BoxLayout):
    def __init__(self, **kw):
        super().__init__(orientation="horizontal", size_hint_y=None, height=150, **kw)
        self.add_widget(Label())
        foto_file = "profil.jpg" if os.path.exists("profil.jpg") else FOTO_LOGO
        if os.path.exists(foto_file):
            foto = KivyImage(source=foto_file, size_hint=(None, None), size=(140, 140),
                             allow_stretch=True, keep_ratio=False)
            self.add_widget(foto)
        else:
            lingkaran = Label(text="[b]313[/b]", markup=True, color=(1,1,1,1), font_size=34,
                              size_hint=(None, None), size=(140, 140))
            with lingkaran.canvas.before:
                Color(*ORANGE)
                lingkaran.bg = Ellipse()
                Color(*MERAH)
                lingkaran.garis = Line(width=3)
            def upd(w, *a):
                w.bg.pos = w.pos; w.bg.size = w.size
                w.garis.ellipse = (w.x, w.y, w.width, w.height)
            lingkaran.bind(pos=upd, size=upd)
            self.add_widget(lingkaran)
        self.add_widget(Label())

class AyamBakarApp(App):
    def build(self):
        self.keranjang = {}; self.label_jumlah = {}
        self.pelanggan = None
        self.mode_daftar = False
        self.foto_ulasan = ""
        self.edit_harga = {}
        self.luar = ScreenManager()
        self.luar.add_widget(self.buat_login())
        s = Screen(name="utama")
        s.add_widget(self.buat_utama())
        self.luar.add_widget(s)
        s = Screen(name="admin")
        s.add_widget(self.buat_admin())
        self.luar.add_widget(s)
        self.luar.current = "login"
        return self.luar

    def buat_login(self):
        s = Screen(name="login")
        box = BoxLayout(orientation="vertical", padding=24, spacing=8)
        with box.canvas.before:
            Color(1, 1, 1, 1); self.lbg = RoundedRectangle(radius=[0])
        box.bind(pos=lambda w, v: setattr(self.lbg, "pos", v),
                 size=lambda w, v: setattr(self.lbg, "size", v))
        banner = RelativeLayout(size_hint_y=None, height=150)
        if os.path.exists(FOTO_LOGO):
            banner.add_widget(KivyImage(source=FOTO_LOGO, allow_stretch=True, keep_ratio=False,
                                        size_hint=(1, 1), pos_hint={"x": 0, "y": 0}))
        else:
            latar = Label(text="[b]AYAM BAKAR 313[/b]", markup=True, color=(1,1,1,1),
                          font_size=28, size_hint=(1, 1), pos_hint={"x": 0, "y": 0})
            with latar.canvas.before:
                Color(*MERAH)
                latar.bg = RoundedRectangle(pos=(0, 0), radius=[20])
            latar.bind(size=lambda w, v: setattr(w.bg, "size", v))
            banner.add_widget(latar)
        box.add_widget(banner)
        self.judul_login = teks_label("Login Pelanggan", DARK, 24, True, 352, 38)
        box.add_widget(self.judul_login)
        self.wadah_nama = daftar_kosong(4)
        self.login_nama = kolom_input("Nama kamu")
        box.add_widget(self.wadah_nama)
        box.add_widget(teks_label("No. WhatsApp", DARK, 15, True, 352, 26))
        self.login_wa = kolom_input("Contoh: 0822...")
        box.add_widget(self.login_wa)
        box.add_widget(teks_label("Sandi", DARK, 15, True, 352, 26))
        self.login_sandi = kolom_input("Sandi kamu", sandi=True)
        box.add_widget(self.login_sandi)
        self.pesan_login = teks_label("", MERAH, 14, False, 352, 28)
        box.add_widget(self.pesan_login)
        self.tombol_login = Button(text="Login", size_hint_y=None, height=54,
                                   background_normal="", background_color=ORANGE, bold=True, font_size=17)
        self.tombol_login.bind(on_release=lambda x: self.proses_login())
        box.add_widget(self.tombol_login)
        self.tombol_mode = Button(text="Belum punya akun? Daftar di sini", size_hint_y=None, height=44,
                                  background_normal="", background_color=(1,1,1,1), color=DARK)
        self.tombol_mode.bind(on_release=lambda x: self.ganti_mode())
        box.add_widget(self.tombol_mode)
        box.add_widget(Label())
        s.add_widget(box)
        return s

    def ganti_mode(self):
        self.mode_daftar = not self.mode_daftar
        self.pesan_login.text = ""
        self.wadah_nama.clear_widgets()
        if self.mode_daftar:
            self.judul_login.text = "[b]Daftar Pelanggan[/b]"
            self.wadah_nama.add_widget(teks_label("Nama", DARK, 15, True, 352, 26))
            self.wadah_nama.add_widget(self.login_nama)
            self.tombol_login.text = "Daftar"
            self.tombol_mode.text = "Sudah punya akun? Login di sini"
        else:
            self.judul_login.text = "[b]Login Pelanggan[/b]"
            self.tombol_login.text = "Login"
            self.tombol_mode.text = "Belum punya akun? Daftar di sini"

    def proses_login(self):
        wa = self.login_wa.text.strip()
        sandi = self.login_sandi.text
        if not wa or not sandi:
            self.pesan_login.text = "No. WhatsApp dan sandi wajib diisi"
            return
        angka = "".join(c for c in wa if c.isdigit())
        if (angka == ADMIN_WA or wa.lower() == "admin") and sandi == ADMIN_SANDI:
            self.login_sandi.text = ""
            self.pesan_login.text = ""
            self.tampil_admin("Dashboard")
            self.luar.current = "admin"
            return
        nama = self.login_nama.text.strip()
        if self.mode_daftar and not nama:
            self.pesan_login.text = "Nama wajib diisi"
            return
        jalur = "/daftar" if self.mode_daftar else "/login"
        hasil, galat = api_post(jalur, {"nama": nama, "hp": wa, "sandi": sandi})
        if galat:
            self.pesan_login.text = galat
            return
        self.pelanggan = {"nama": hasil["nama"], "wa": wa, "id": hasil["id"]}
        self.login_sandi.text = ""
        self.input_nama.text = self.pelanggan["nama"]
        self.input_wa.text = self.pelanggan["wa"]
        self.input_cek.text = self.pelanggan["nama"]
        self.ulasan_nama.text = self.pelanggan["nama"]
        self.login_sebagai.text = f"Login sebagai: {self.pelanggan['nama']} ({self.pelanggan['wa']})"
        self.info.text = f"[b]Halo, {self.pelanggan['nama']}[/b]"
        self.cek_status()
        self.luar.current = "utama"

    def logout(self):
        self.pelanggan = None
        self.luar.current = "login"

    def ke_menu_utama(self):
        self.pelanggan = {"nama": "Admin", "wa": ADMIN_WA}
        self.input_nama.text = "Admin"
        self.input_wa.text = ADMIN_WA
        self.input_cek.text = "Admin"
        self.ulasan_nama.text = "Admin"
        self.login_sebagai.text = "Login sebagai: Admin"
        self.info.text = "[b]Halo, Admin[/b]"
        self.pindah("Beranda")
        self.luar.current = "utama"

    def buat_admin(self):
        root = BoxLayout(orientation="vertical")
        with root.canvas.before:
            Color(1, 1, 1, 1); self.abg = RoundedRectangle(radius=[0])
        root.bind(pos=lambda w, v: setattr(self.abg, "pos", v),
                  size=lambda w, v: setattr(self.abg, "size", v))
        header = BoxLayout(size_hint_y=None, height=76, padding=[16, 12], spacing=8)
        with header.canvas.before:
            Color(*ORANGE); self.ahbg = RoundedRectangle(radius=[0, 0, 24, 24])
        header.bind(pos=lambda w, v: setattr(self.ahbg, "pos", v),
                    size=lambda w, v: setattr(self.ahbg, "size", v))
        judul = BoxLayout(orientation="vertical")
        judul.add_widget(teks_label("Admin Panel", (1,1,1,1), 22, True, 170, 34))
        judul.add_widget(teks_label("Ayam Bakar 313", (1,1,1,1), 13, False, 170, 22))
        header.add_widget(judul)
        utama = Button(text="Menu Utama", size_hint=(None, None), size=(104, 44),
                       background_normal="", background_color=(1,1,1,1), color=ORANGE, bold=True, font_size=13)
        utama.bind(on_release=lambda x: self.ke_menu_utama())
        header.add_widget(utama)
        keluar = Button(text="Keluar", size_hint=(None, None), size=(74, 44),
                        background_normal="", background_color=(1,1,1,1), color=ORANGE, bold=True, font_size=13)
        keluar.bind(on_release=lambda x: self.logout())
        header.add_widget(keluar)
        root.add_widget(header)
        nav_scroll = ScrollView(size_hint_y=None, height=56, do_scroll_y=False)
        nav = BoxLayout(size_hint_x=None, spacing=8, padding=[12, 8])
        nav.bind(minimum_width=nav.setter("width"))
        self.tombol_admin = {}
        for t in ["Dashboard", "Pesanan", "Pembayaran", "Edit Menu", "Keuangan", "Pelanggan", "Ulasan"]:
            b = Button(text=t, size_hint=(None, None), size=(104, 40),
                       background_normal="", background_color=KOLOM, color=DARK, bold=True, font_size=13)
            b.bind(on_release=lambda x, t=t: self.tampil_admin(t))
            self.tombol_admin[t] = b
            nav.add_widget(b)
        nav_scroll.add_widget(nav)
        root.add_widget(nav_scroll)
        scroll = ScrollView()
        self.admin_isi = daftar_kosong(12)
        self.admin_isi.padding = [16, 10, 16, 16]
        scroll.add_widget(self.admin_isi)
        root.add_widget(scroll)
        return root

    def kartu_stat(self, judul, nilai, bawah):
        kartu = kartu_putih(104)
        kartu.add_widget(teks_label(judul, GRAY, 13, False, 150, 24))
        kartu.add_widget(teks_label(nilai, DARK, 24, True, 150, 36))
        kartu.add_widget(teks_label(bawah, GRAY, 12, False, 150, 24))
        return kartu

    def admin_chat_wa(self, wa, nama):
        nomor = "".join(c for c in wa if c.isdigit())
        if nomor.startswith("0"):
            nomor = "62" + nomor[1:]
        teks = f"Halo {nama}, ini admin Ayam Bakar 313."
        webbrowser.open(f"https://wa.me/{nomor}?text={quote(teks)}")

    def tampil_admin(self, tab):
        for t, b in self.tombol_admin.items():
            aktif = t == tab
            b.background_color = ORANGE if aktif else KOLOM
            b.color = (1,1,1,1) if aktif else DARK
        pesanan = list(reversed(api_get("/pesanan") or []))
        for p in pesanan:
            p["metode"] = p.get("metode_bayar", "")
            p["wa"] = p.get("hp", "")
        pelanggan = {x["hp"]: {"nama": x["nama"]} for x in (api_get("/pelanggan") or [])}
        ulasan = list(reversed(api_get("/ulasan") or []))
        self.admin_isi.clear_widgets()
        self.admin_isi.add_widget(teks_label(tab, DARK, 26, True, 368, 40))
        if tab == "Dashboard":
            self.admin_isi.add_widget(teks_label("Ringkasan usaha Ayam Bakar 313", GRAY, 14, False, 368, 26))
            lunas = [p for p in pesanan if p.get("pembayaran") == "LUNAS"]
            belum = [p for p in pesanan if p.get("pembayaran") != "LUNAS"]
            proses = [p for p in pesanan if p.get("status") not in ("SELESAI",)]
            total_lunas = sum(p["total"] for p in lunas)
            bintang = []
            for u in ulasan:
                teks = u.get("bintang", "")
                if "(" in teks:
                    try: bintang.append(int(teks.split("(")[1][0]))
                    except Exception: pass
            rata = f"{sum(bintang)/len(bintang):.1f}".replace(".", ",") if bintang else "0"
            baris = BoxLayout(size_hint_y=None, height=104, spacing=10)
            baris.add_widget(self.kartu_stat("Pesanan masuk", str(len(pesanan)), f"{len(proses)} belum selesai"))
            baris.add_widget(self.kartu_stat("Pembayaran masuk", rupiah(total_lunas), f"{len(belum)} belum lunas"))
            self.admin_isi.add_widget(baris)
            baris = BoxLayout(size_hint_y=None, height=104, spacing=10)
            baris.add_widget(self.kartu_stat("Pelanggan", str(len(pelanggan)), "akun terdaftar"))
            baris.add_widget(self.kartu_stat("Rating ulasan", f"{rata} / 5", f"dari {len(ulasan)} ulasan"))
            self.admin_isi.add_widget(baris)
            self.admin_isi.add_widget(teks_label("Pesanan terbaru", DARK, 20, True, 368, 34))
            if not pesanan:
                self.admin_isi.add_widget(teks_label("Belum ada pesanan", GRAY, 15, False, 368, 30))
            for p in reversed(pesanan[-5:]):
                kartu = kartu_putih(84)
                kartu.add_widget(teks_label(f"#{p.get('id','-')} {p['nama']} - {rupiah(p['total'])}", DARK, 15, True, 340, 28))
                kartu.add_widget(teks_label(f"{p.get('isi','')} | {p.get('status','BARU')}", GRAY, 13, False, 340, 26))
                self.admin_isi.add_widget(kartu)
            self.admin_isi.add_widget(teks_label("Pembayaran", DARK, 20, True, 368, 34))
            for metode in ["DANA", "QRIS"]:
                jml = sum(p["total"] for p in lunas if p.get("metode") == metode)
                kartu = kartu_putih(56)
                kartu.add_widget(teks_label(f"{metode}: [b]{rupiah(jml)}[/b]", DARK, 16, False, 340, 30))
                self.admin_isi.add_widget(kartu)
            self.admin_isi.add_widget(teks_label("Ulasan terbaru", DARK, 20, True, 368, 34))
            if not ulasan:
                self.admin_isi.add_widget(teks_label("Belum ada ulasan", GRAY, 15, False, 368, 30))
            for u in reversed(ulasan[-3:]):
                kartu = kartu_putih(84)
                kartu.add_widget(teks_label(u["nama"], DARK, 15, True, 340, 28))
                kartu.add_widget(teks_label(u["teks"], GRAY, 14, False, 340, 26))
                self.admin_isi.add_widget(kartu)
        elif tab in ("Pesanan", "Pembayaran"):
            if not pesanan:
                self.admin_isi.add_widget(teks_label("Belum ada pesanan", GRAY, 15, False, 368, 30))
            for i, p in reversed(list(enumerate(pesanan))):
                kartu = kartu_putih(226)
                kartu.add_widget(teks_label(f"#{p.get('id','-')} - {p['nama']}", DARK, 17, True, 340, 30))
                kartu.add_widget(teks_label(p.get("isi", ""), GRAY, 13, False, 340, 26))
                kartu.add_widget(teks_label(f"Total: {rupiah(p['total'])} | {p.get('metode','')}", DARK, 15, False, 340, 28))
                kartu.add_widget(teks_label(f"Status: [b]{p.get('status','BARU')}[/b] | [b]{p.get('pembayaran','BELUM LUNAS')}[/b]", DARK, 15, False, 340, 28))
                kartu.add_widget(teks_label(p.get("alamat", ""), GRAY, 13, False, 340, 26))
                baris = BoxLayout(size_hint_y=None, height=46, spacing=10)
                ganti = Button(text="Ganti Status", background_normal="", background_color=ORANGE, bold=True, font_size=13)
                ganti.bind(on_release=lambda x, i=i: self.admin_ganti_status(i, tab))
                lunas_btn = Button(text="Lunas / Belum", background_normal="", background_color=HIJAU, bold=True, font_size=13)
                lunas_btn.bind(on_release=lambda x, i=i: self.admin_ganti_lunas(i, tab))
                baris.add_widget(ganti); baris.add_widget(lunas_btn)
                kartu.add_widget(baris)
                self.admin_isi.add_widget(kartu)
        elif tab == "Edit Menu":
            self.edit_harga = {}
            for nama, desc, harga, foto in MENU:
                kartu = kartu_putih(132)
                kartu.add_widget(teks_label(nama, DARK, 17, True, 340, 30))
                kartu.add_widget(teks_label(desc, GRAY, 13, False, 340, 26))
                inp = kolom_input("Harga")
                inp.text = str(harga)
                inp.background_color = (1,1,1,1)
                self.edit_harga[nama] = inp
                kartu.add_widget(inp)
                self.admin_isi.add_widget(kartu)
            simpan = Button(text="SIMPAN HARGA", size_hint_y=None, height=54,
                            background_normal="", background_color=ORANGE, bold=True, font_size=16)
            simpan.bind(on_release=lambda x: self.admin_simpan_menu())
            
            self.admin_isi.add_widget(simpan)
        elif tab == "Keuangan":
            lunas = [p for p in pesanan if p.get("pembayaran") == "LUNAS"]
            belum = [p for p in pesanan if p.get("pembayaran") != "LUNAS"]
            for judul, nilai in [
                ("Total pendapatan lunas", rupiah(sum(p["total"] for p in lunas))),
                ("Belum lunas", rupiah(sum(p["total"] for p in belum))),
                ("DANA lunas", rupiah(sum(p["total"] for p in lunas if p.get("metode") == "DANA"))),
                ("QRIS lunas", rupiah(sum(p["total"] for p in lunas if p.get("metode") == "QRIS"))),
                ("Jumlah pesanan", str(len(pesanan))),
            ]:
                kartu = kartu_putih(76)
                kartu.add_widget(teks_label(judul, GRAY, 14, False, 340, 26))
                kartu.add_widget(teks_label(nilai, DARK, 22, True, 340, 34))
                self.admin_isi.add_widget(kartu)
        elif tab == "Pelanggan":
            if not pelanggan:
                self.admin_isi.add_widget(teks_label("Belum ada pelanggan", GRAY, 15, False, 368, 30))
            for wa, data in pelanggan.items():
                kartu = kartu_putih(132)
                kartu.add_widget(teks_label(data.get("nama", "-"), DARK, 17, True, 340, 30))
                kartu.add_widget(teks_label(wa, GRAY, 14, False, 340, 26))
                chat = Button(text="Chat WhatsApp", size_hint_y=None, height=48,
                              background_normal="", background_color=HIJAU, bold=True, font_size=15)
                chat.bind(on_release=lambda x, wa=wa, nama=data.get("nama", ""): self.admin_chat_wa(wa, nama))
                kartu.add_widget(chat)
                self.admin_isi.add_widget(kartu)
        elif tab == "Ulasan":
            if not ulasan:
                self.admin_isi.add_widget(teks_label("Belum ada ulasan", GRAY, 15, False, 368, 30))
            for u in reversed(ulasan):
                kartu = kartu_putih(104)
                kartu.add_widget(teks_label(u["nama"], DARK, 16, True, 340, 28))
                bintang = Label(text=u.get("bintang", ""), font_name=FONT_EMOT, color=ORANGE,
                                font_size=15, halign="left", valign="middle", size_hint_y=None, height=26)
                bintang.bind(width=lambda w, v: setattr(w, "text_size", (v, 26)))
                kartu.add_widget(bintang)
                kartu.add_widget(teks_label(u["teks"], DARK, 15, False, 340, 28))
                self.admin_isi.add_widget(kartu)

    def admin_ganti_status(self, i, tab):
        pesanan = list(reversed(api_get("/pesanan") or []))
        urutan = ["BARU", "DIPROSES", "DIANTAR", "SELESAI"]
        sekarang = pesanan[i].get("status", "BARU")
        baru = urutan[(urutan.index(sekarang) + 1) % len(urutan)] if sekarang in urutan else "DIPROSES"
        api_post(f"/pesanan/{pesanan[i]['id']}/status?status={baru}", {})
        self.tampil_admin(tab)

    def admin_ganti_lunas(self, i, tab):
        pesanan = list(reversed(api_get("/pesanan") or []))
        baru = "BELUM LUNAS" if pesanan[i].get("pembayaran") == "LUNAS" else "LUNAS"
        api_post(f"/pesanan/{pesanan[i]['id']}/pembayaran?pembayaran={baru.replace(' ', '%20')}", {})
        self.tampil_admin(tab)

    def admin_simpan_menu(self):
        global MENU, HARGA
        baru = []
        for nama, desc, harga, foto in MENU:
            teks = self.edit_harga[nama].text.strip().replace(".", "").replace(",", "")
            baru.append((nama, desc, int(teks) if teks.isdigit() else harga, foto))
            api_post(f"/menu/{MENU_ID[nama]}/harga?harga={baru[-1][2]}", {})
        MENU = baru
        HARGA = {n: h for n, d, h, f in MENU}
        simpan_json(FILE_MENU, [list(x) for x in MENU])
        self.saring_menu(self.input_cari.text)
        self.tampil_admin("Edit Menu")

    def saring_menu(self, kata=""):
        kata = kata.strip().lower()
        self.label_jumlah = {}
        self.grid_beranda.clear_widgets()
        ketemu = False
        for nama, desc, harga, foto in MENU:
            if kata and kata not in nama.lower():
                continue
            ketemu = True
            self.grid_beranda.add_widget(Card(nama, desc, harga, foto, self))
        if not ketemu:
            self.grid_beranda.add_widget(teks_label("Menu tidak ditemukan", GRAY, 16, False, 360, 36))

    def lihat_semua(self, *a):
        self.input_cari.text = ""
        self.grid_semua.clear_widgets()
        for nama, desc, harga, foto in MENU:
            self.grid_semua.add_widget(Card(nama, desc, harga, foto, self))
        self.info.text = "[b]Semua menu[/b]"
        self.sm.current = "SemuaMenu"

    def buat_utama(self):
        root = BoxLayout(orientation="vertical")
        with root.canvas.before:
            Color(*BG); self.rbg = RoundedRectangle(radius=[0])
        root.bind(pos=lambda w, v: setattr(self.rbg, "pos", v),
                  size=lambda w, v: setattr(self.rbg, "size", v))
        header = BoxLayout(orientation="vertical", size_hint_y=None, height=150, padding=[16, 12], spacing=8)
        with header.canvas.before:
            Color(*MERAH_TUA); self.hbg = RoundedRectangle(radius=[0, 0, 28, 28])
        header.bind(pos=lambda w, v: setattr(self.hbg, "pos", v),
                    size=lambda w, v: setattr(self.hbg, "size", v))
        baris_judul = BoxLayout(size_hint_y=None, height=62, spacing=8)
        judul = BoxLayout(orientation="vertical")
        judul_utama = Label(text="[b]AYAM BAKAR [color=FDE047]313[/color][/b]", markup=True,
                            color=(1,1,1,1), font_size=26, halign="left", valign="middle",
                            size_hint_y=None, height=36)
        judul_utama.bind(width=lambda w, v: setattr(w, "text_size", (v, 36)))
        judul.add_widget(judul_utama)
        judul.add_widget(teks_label("Ayam Bakar • Nurfakihna | Oengkolaki", (1,1,1,1), 13, False, 290, 24))
        baris_judul.add_widget(judul)
        area_keranjang = RelativeLayout(size_hint=(None, None), size=(62, 62))
        tombol_keranjang = Button(text="🛒", font_name=FONT_EMOT, font_size=28,
                                  color=(0, 0, 0, 1),
                                  background_normal="", background_color=(0, 0, 0, 0),
                                  size_hint=(None, None), size=(56, 56),
                                  pos_hint={"x": 0, "y": 0})
        with tombol_keranjang.canvas.before:
            Color(*ORANGE)
            tombol_keranjang.bg = Ellipse(pos=(0, 0), size=(56, 56))
        tombol_keranjang.bind(on_release=lambda x: self.pindah("Keranjang"))
        area_keranjang.add_widget(tombol_keranjang)
        self.badge = Label(text="[b]0[/b]", markup=True, color=DARK, font_size=13,
                           halign="center", valign="middle", text_size=(24, 24),
                           size_hint=(None, None), size=(24, 24),
                           pos_hint={"right": 1, "top": 1})
        with self.badge.canvas.before:
            Color(*KUNING)
            self.badge.bg = Ellipse(pos=(0, 0), size=(24, 24))
        area_keranjang.add_widget(self.badge)
        baris_judul.add_widget(area_keranjang)
        header.add_widget(baris_judul)
        self.input_cari = TextInput(hint_text="Cari menu favoritmu...", multiline=False,
                                    size_hint_y=None, height=52, padding=[16, 15],
                                    background_normal="", background_active="",
                                    background_color=(1,1,1,1), foreground_color=DARK,
                                    hint_text_color=GRAY, font_size=15)
        self.input_cari.bind(text=lambda w, v: self.saring_menu(v))
        header.add_widget(self.input_cari)
        root.add_widget(header)
        wadah_info = BoxLayout(size_hint_y=None, height=32, padding=[16, 0])
        self.info = teks_label("", ORANGE, 14, True, 368, 32)
        wadah_info.add_widget(self.info)
        root.add_widget(wadah_info)
        self.sm = ScreenManager()

        s = Screen(name="Beranda")
        scroll = ScrollView()
        box = daftar_kosong(14)
        box.padding = [16, 6, 16, 16]
        promo = BoxLayout(orientation="vertical", size_hint_y=None, height=196, padding=20, spacing=6)
        with promo.canvas.before:
            Color(*MERAH_TUA)
            self.prbg = RoundedRectangle(radius=[24])
        promo.bind(pos=lambda w, v: setattr(self.prbg, "pos", v),
                   size=lambda w, v: setattr(self.prbg, "size", v))
        promo.add_widget(teks_label("Paket Komplit", (1,1,1,1), 30, True, 328, 42))
        promo.add_widget(teks_label("CUMA Rp 25.000", KUNING, 30, True, 328, 42))
        baris_promo = BoxLayout(size_hint_y=None, height=44, spacing=10)
        gratis = Button(text="Gratis Ongkir", size_hint=(None, None), size=(124, 40),
                        background_normal="", background_color=(1,1,1,1), color=MERAH,
                        bold=True, font_size=13)
        pesan_promo = Button(text="Pesan Sekarang ›", size_hint=(None, None), size=(150, 40),
                             background_normal="", background_color=(1,1,1,1), color=MERAH,
                             bold=True, font_size=13)
        gratis.bind(on_release=lambda x: setattr(self.info, "text", "[b]Paket Komplit gratis ongkir[/b]"))
        pesan_promo.bind(on_release=lambda x: (self.ubah("Paket Komplit", 1), self.pindah("Keranjang")))
        baris_promo.add_widget(gratis); baris_promo.add_widget(pesan_promo)
        promo.add_widget(baris_promo)
        box.add_widget(promo)
        baris_lihat = BoxLayout(size_hint_y=None, height=46)
        baris_lihat.add_widget(Label())
        lihat = Button(text="Lihat Semua ›", size_hint=(None, None), size=(140, 44),
                       background_normal="", background_color=ORANGE,
                       color=(1,1,1,1), bold=True, font_size=14)
        lihat.bind(on_release=self.lihat_semua)
        baris_lihat.add_widget(lihat)
        box.add_widget(baris_lihat)
        self.grid_beranda = daftar_kosong(16)
        box.add_widget(self.grid_beranda)
        scroll.add_widget(box); s.add_widget(scroll); self.sm.add_widget(s)
        self.saring_menu()

        s = Screen(name="SemuaMenu")
        scroll = ScrollView()
        box = daftar_kosong(14)
        box.padding = [16, 6, 16, 16]
        baris_atas = BoxLayout(size_hint_y=None, height=48, spacing=10)
        kembali = Button(text="‹ Kembali", size_hint=(None, None), size=(110, 44),
                         background_normal="", background_color=ORANGE,
                         color=(1,1,1,1), bold=True, font_size=14)
        kembali.bind(on_release=lambda x: self.pindah("Beranda"))
        baris_atas.add_widget(kembali)
        baris_atas.add_widget(teks_label("Semua Menu", DARK, 24, True, 220, 48))
        box.add_widget(baris_atas)
        self.grid_semua = daftar_kosong(16)
        box.add_widget(self.grid_semua)
        scroll.add_widget(box); s.add_widget(scroll); self.sm.add_widget(s)

        s = Screen(name="Keranjang")
        scroll = ScrollView()
        box = daftar_kosong(10)
        box.padding = [20, 16, 20, 20]
        box.add_widget(teks_label("Keranjang", DARK, 26, True, 360, 40))
        self.daftar_keranjang = daftar_kosong(6)
        box.add_widget(self.daftar_keranjang)
        box.add_widget(teks_label("Detail Pesanan", DARK, 22, True, 360, 38))
        box.add_widget(teks_label("Nama", DARK, 15, True, 360, 28))
        self.input_nama = kolom_input("Nama kamu")
        box.add_widget(self.input_nama)
        box.add_widget(teks_label("No. WhatsApp", DARK, 15, True, 360, 28))
        self.input_wa = kolom_input("No. WhatsApp kamu")
        box.add_widget(self.input_wa)
        box.add_widget(teks_label("Alamat", DARK, 15, True, 360, 28))
        self.input_alamat = kolom_input("Tulis alamat pengiriman...")
        box.add_widget(self.input_alamat)
        box.add_widget(teks_label("Tanggal", DARK, 15, True, 360, 28))
        self.input_tanggal = kolom_input("dd/mm/tttt")
        self.input_tanggal.text = datetime.now().strftime("%d/%m/%Y")
        box.add_widget(self.input_tanggal)
        box.add_widget(teks_label("Jam Antar", DARK, 15, True, 360, 28))
        self.pilih_jam = pilihan("Siang 11:00 - 13:00",
                                 ["Pagi 08:00 - 10:00", "Siang 11:00 - 13:00",
                                  "Sore 15:00 - 17:00", "Malam 18:00 - 20:00"])
        box.add_widget(self.pilih_jam)
        box.add_widget(teks_label("Metode Pembayaran", DARK, 15, True, 360, 28))
        self.pilih_bayar = pilihan("DANA", ["DANA", "QRIS"])
        box.add_widget(self.pilih_bayar)
        kotak_dana = BoxLayout(orientation="vertical", size_hint_y=None, height=158, padding=16, spacing=4)
        with kotak_dana.canvas.before:
            Color(*BIRU_MUDA)
            self.dbg = RoundedRectangle(radius=[18])
        kotak_dana.bind(pos=lambda w, v: setattr(self.dbg, "pos", v),
                        size=lambda w, v: setattr(self.dbg, "size", v))
        kotak_dana.add_widget(teks_label("Transfer ke DANA:", DARK, 16, True, 328, 28))
        kotak_dana.add_widget(teks_label(NOMOR_DANA, DARK, 24, True, 328, 36))
        kotak_dana.add_widget(teks_label("Ayam Bakar 313", DARK, 15, False, 328, 28))
        salin = Button(text="Salin Nomor DANA", size_hint_y=None, height=48,
                       background_normal="", background_color=ORANGE, bold=True, font_size=15)
        salin.bind(on_release=lambda x: self.salin_dana())
        kotak_dana.add_widget(salin)
        box.add_widget(kotak_dana)
        self.label_qris = teks_label("Scan QRIS ini untuk bayar:", DARK, 16, True, 360, 0)
        box.add_widget(self.label_qris)
        file_qris = "qris.jpg" if os.path.exists("qris.jpg") else "qris.png"
        self.foto_qris = KivyImage(source=file_qris if os.path.exists(file_qris) else "",
                                   size_hint_y=None, height=0,
                                   allow_stretch=True, keep_ratio=True)
        box.add_widget(self.foto_qris)
        self.pilih_bayar.bind(text=self.ganti_bayar)
        baris_total = BoxLayout(size_hint_y=None, height=40)
        baris_total.add_widget(teks_label("Total Bayar", DARK, 18, True, 200, 40))
        self.total_label = teks_label("Rp 0", MERAH, 20, True, 150, 40)
        self.total_label.halign = "right"
        baris_total.add_widget(self.total_label)
        box.add_widget(baris_total)
        pesan = Button(text="Pesan Sekarang", size_hint_y=None, height=54,
                       background_normal="", background_color=ORANGE, bold=True, font_size=16)
        pesan.bind(on_release=lambda x: self.checkout())
        box.add_widget(pesan)
        via_wa = Button(text="PESAN VIA WHATSAPP", size_hint_y=None, height=54,
                        background_normal="", background_color=HIJAU, bold=True, font_size=16)
        via_wa.bind(on_release=lambda x: self.pesan_via_wa())
        box.add_widget(via_wa)
        scroll.add_widget(box); s.add_widget(scroll); self.sm.add_widget(s)

        s = Screen(name="Pesanan")
        box = BoxLayout(orientation="vertical", padding=20, spacing=12)
        box.add_widget(teks_label("Pesanan Saya", DARK, 24, True, 360, 40))
        box.add_widget(teks_label("Ketik nama yang kamu pakai saat pesan:", DARK, 15, False, 360, 30))
        self.input_cek = kolom_input("Nama kamu")
        box.add_widget(self.input_cek)
        cek = Button(text="CEK STATUS", size_hint_y=None, height=52,
                     background_normal="", background_color=ORANGE, bold=True, font_size=16)
        cek.bind(on_release=lambda x: self.cek_status())
        box.add_widget(cek)
        scroll = ScrollView()
        self.daftar_pesanan = daftar_kosong(12)
        self.daftar_pesanan.add_widget(teks_label("Belum ada pesanan", GRAY, 15, False, 360, 32))
        scroll.add_widget(self.daftar_pesanan)
        box.add_widget(scroll)
        s.add_widget(box); self.sm.add_widget(s)

        s = Screen(name="Profil")
        scroll = ScrollView()
        box = daftar_kosong(12)
        box.padding = [20, 16, 20, 20]
        kartu = BoxLayout(orientation="vertical", size_hint_y=None, height=430, padding=20, spacing=6)
        with kartu.canvas.before:
            Color(1, 1, 1, 1)
            self.pbg = RoundedRectangle(radius=[24])
        kartu.bind(pos=lambda w, v: setattr(self.pbg, "pos", v),
                   size=lambda w, v: setattr(self.pbg, "size", v))
        kartu.add_widget(FotoBulat())
        kartu.add_widget(teks_label("Ayam Bakar 313", DARK, 26, True, 320, 40, "center"))
        kartu.add_widget(teks_label("Oleh: Nurfakihna", DARK, 17, False, 320, 28, "center"))
        kartu.add_widget(teks_label("Oengkolaki", DARK, 17, False, 320, 28, "center"))
        kartu.add_widget(teks_label(NOMOR_DANA, DARK, 17, False, 320, 28, "center"))
        keluar = Button(text="Keluar / Logout", size_hint_y=None, height=54,
                        background_normal="", background_color=ABU_TOMBOL, bold=True, font_size=16)
        keluar.bind(on_release=lambda x: self.logout())
        kartu.add_widget(keluar)
        self.login_sebagai = teks_label("Login sebagai: -", GRAY, 14, False, 320, 30, "center")
        kartu.add_widget(self.login_sebagai)
        box.add_widget(kartu)
        box.add_widget(teks_label("Kasih Ulasan", DARK, 24, True, 360, 40))
        self.ulasan_nama = kolom_input("Nama kamu")
        self.ulasan_nama.background_color = (1, 1, 1, 1)
        box.add_widget(self.ulasan_nama)
        self.ulasan_bintang = pilihan("⭐⭐⭐⭐⭐ (5)",
                                      ["⭐⭐⭐⭐⭐ (5)", "⭐⭐⭐⭐ (4)", "⭐⭐⭐ (3)",
                                       "⭐⭐ (2)", "⭐ (1)"])
        self.ulasan_bintang.font_name = FONT_EMOT
        box.add_widget(self.ulasan_bintang)
        self.ulasan_teks = kolom_input("Gimana rasanya?")
        self.ulasan_teks.background_color = (1, 1, 1, 1)
        box.add_widget(self.ulasan_teks)
        self.pratinjau = KivyImage(size_hint_y=None, height=0, allow_stretch=True, keep_ratio=True)
        box.add_widget(self.pratinjau)
        baris_foto = BoxLayout(size_hint_y=None, height=54, spacing=12)
        ambil = Button(text="Ambil Foto", background_normal="", background_color=ORANGE, bold=True, font_size=15)
        ambil.bind(on_release=lambda x: self.buka_kamera())
        galeri = Button(text="Dari Galeri", background_normal="", background_color=ABU_TOMBOL, bold=True, font_size=15)
        galeri.bind(on_release=lambda x: self.buka_galeri())
        baris_foto.add_widget(ambil); baris_foto.add_widget(galeri)
        box.add_widget(baris_foto)
        kirim = Button(text="KIRIM ULASAN", size_hint_y=None, height=54,
                       background_normal="", background_color=ORANGE, bold=True, font_size=16)
        kirim.bind(on_release=lambda x: self.kirim_ulasan())
        box.add_widget(kirim)
        box.add_widget(teks_label("Ulasan Pelanggan", DARK, 22, True, 360, 38))
        self.daftar_ulasan = daftar_kosong(12)
        box.add_widget(self.daftar_ulasan)
        box.add_widget(teks_label("© 2026 Ayam Bakar 313", GRAY, 13, False, 360, 28, "center"))
        scroll.add_widget(box); s.add_widget(scroll); self.sm.add_widget(s)
        root.add_widget(self.sm)

        nav = BoxLayout(size_hint_y=None, height=62)
        self.tombol_nav = {}
        for ikon, t in [("🏠", "Beranda"), ("🧾", "Pesanan"), ("🛒", "Keranjang"), ("👤", "Profil")]:
            b = Button(text=f"{ikon}\n{t}", font_name=FONT_EMOT, halign="center",
                       background_normal="", background_color=(1,1,1,1),
                       color=GRAY, font_size=13)
            b.bind(on_release=lambda x, t=t: self.pindah(t))
            self.tombol_nav[t] = b; nav.add_widget(b)
        root.add_widget(nav)
        self.segarkan()
        self.tampil_ulasan()
        self.pindah("Beranda")
        return root

    def ganti_bayar(self, spinner, teks):
        if teks == "QRIS":
            if self.foto_qris.source:
                self.label_qris.height = 28
                self.foto_qris.height = 300
                self.foto_qris.reload()
            else:
                self.info.text = "[b]Foto qris.jpg belum ada di folder main.py[/b]"
        else:
            self.label_qris.height = 0
            self.foto_qris.height = 0

    def pasang_foto(self, path):
        self.foto_ulasan = path
        self.pratinjau.source = path
        self.pratinjau.height = 160
        self.pratinjau.reload()
        self.info.text = "[b]Foto terpasang, tinggal kirim ulasan[/b]"

    def buka_kamera(self):
        try:
            from kivy.uix.camera import Camera
            kamera = Camera(play=True, resolution=(640, 480))
        except Exception:
            self.info.text = "[b]Kamera tidak ketemu di laptop ini[/b]"
            return
        isi = BoxLayout(orientation="vertical", spacing=10, padding=10)
        isi.add_widget(kamera)
        baris = BoxLayout(size_hint_y=None, height=52, spacing=10)
        jepret = Button(text="Jepret", background_normal="", background_color=ORANGE, bold=True)
        batal = Button(text="Batal", background_normal="", background_color=ABU_TOMBOL, bold=True)
        baris.add_widget(jepret); baris.add_widget(batal)
        isi.add_widget(baris)
        popup = Popup(title="Ambil Foto", content=isi, size_hint=(0.95, 0.85))
        def ambil(x):
            nama_file = "foto_ulasan_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".png"
            kamera.export_to_png(nama_file)
            kamera.play = False
            popup.dismiss()
            self.pasang_foto(nama_file)
        jepret.bind(on_release=ambil)
        batal.bind(on_release=lambda x: (setattr(kamera, "play", False), popup.dismiss()))
        popup.open()

    def buka_galeri(self):
        pemilih = FileChooserListView(filters=["*.png", "*.jpg", "*.jpeg"],
                                      path=os.path.expanduser("~"))
        isi = BoxLayout(orientation="vertical", spacing=10, padding=10)
        isi.add_widget(pemilih)
        baris = BoxLayout(size_hint_y=None, height=52, spacing=10)
        pilih = Button(text="Pilih Foto Ini", background_normal="", background_color=ORANGE, bold=True)
        batal = Button(text="Batal", background_normal="", background_color=ABU_TOMBOL, bold=True)
        baris.add_widget(pilih); baris.add_widget(batal)
        isi.add_widget(baris)
        popup = Popup(title="Dari Galeri", content=isi, size_hint=(0.95, 0.9))
        def ambil(x):
            if not pemilih.selection:
                return
            asal = pemilih.selection[0]
            nama_file = "foto_ulasan_" + datetime.now().strftime("%Y%m%d_%H%M%S") + os.path.splitext(asal)[1]
            shutil.copy(asal, nama_file)
            popup.dismiss()
            self.pasang_foto(nama_file)
        pilih.bind(on_release=ambil)
        batal.bind(on_release=lambda x: popup.dismiss())
        popup.open()

    def kirim_ulasan(self):
        nama = self.ulasan_nama.text.strip()
        teks = self.ulasan_teks.text.strip()
        if not nama or not teks:
            self.info.text = "[b]Isi nama dan ulasannya dulu ya[/b]"
            return
        hasil, galat = api_post("/ulasan", {
            "nama": nama, "bintang": self.ulasan_bintang.text, "teks": teks,
            "foto": self.foto_ulasan,
            "tanggal": datetime.now().strftime("%d/%m/%Y %H:%M")})
        if galat:
            self.info.text = f"[b]{galat}[/b]"
            return
        self.ulasan_teks.text = ""
        self.foto_ulasan = ""
        self.pratinjau.source = ""
        self.pratinjau.height = 0
        self.tampil_ulasan()
        self.info.text = "[b]Ulasan terkirim, terima kasih[/b]"

    def tampil_ulasan(self):
        semua = list(reversed(api_get("/ulasan") or []))
        self.daftar_ulasan.clear_widgets()
        if not semua:
            self.daftar_ulasan.add_widget(teks_label("Belum ada ulasan.", DARK, 16, False, 360, 32))
            return
        for u in reversed(semua):
            ada_foto = u.get("foto") and os.path.exists(u["foto"])
            kartu = BoxLayout(orientation="vertical", size_hint_y=None,
                              height=230 if ada_foto else 104, padding=14, spacing=2)
            with kartu.canvas.before:
                Color(1, 1, 1, 1)
                bg = RoundedRectangle(radius=[16])
            kartu.bind(pos=lambda w, v, bg=bg: setattr(bg, "pos", v),
                       size=lambda w, v, bg=bg: setattr(bg, "size", v))
            kartu.add_widget(teks_label(u["nama"], DARK, 16, True, 332, 28))
            bintang = Label(text=u.get("bintang", ""), font_name=FONT_EMOT, color=ORANGE,
                            font_size=15, halign="left", valign="middle",
                            size_hint_y=None, height=26)
            bintang.bind(width=lambda w, v: setattr(w, "text_size", (v, 26)))
            kartu.add_widget(bintang)
            kartu.add_widget(teks_label(u["teks"], DARK, 15, False, 332, 28))
            if ada_foto:
                kartu.add_widget(KivyImage(source=u["foto"], size_hint_y=None, height=120,
                                           allow_stretch=True, keep_ratio=True))
            self.daftar_ulasan.add_widget(kartu)

    def salin_dana(self):
        Clipboard.copy(NOMOR_DANA.replace("-", ""))
        self.info.text = "[b]Nomor DANA tersalin[/b]"

    def ubah(self, nama, delta):
        jml = max(0, self.keranjang.get(nama, 0) + delta)
        if jml: self.keranjang[nama] = jml
        else: self.keranjang.pop(nama, None)
        for lbl in self.label_jumlah.get(nama, []):
            lbl.text = str(jml)
        self.segarkan()

    def segarkan(self):
        total_item = sum(self.keranjang.values())
        total = sum(HARGA[n] * j for n, j in self.keranjang.items())
        self.badge.text = f"[b]{total_item}[/b]"
        if total_item:
            self.info.text = f"[b]Keranjang: {total_item} item - {rupiah(total)}[/b]"
        elif self.pelanggan:
            self.info.text = f"[b]Halo, {self.pelanggan['nama']}[/b]"
        self.daftar_keranjang.clear_widgets()
        if not self.keranjang:
            self.daftar_keranjang.add_widget(teks_label("Keranjang kosong. Pilih menu di Beranda dulu ya", GRAY, 15, False, 360, 44))
        else:
            for n, j in self.keranjang.items():
                baris = BoxLayout(size_hint_y=None, height=34)
                baris.add_widget(teks_label(f"{n} x{j}", DARK, 15, False, 240, 34))
                kanan = teks_label(rupiah(HARGA[n] * j), DARK, 15, True, 110, 34)
                kanan.halign = "right"
                baris.add_widget(kanan)
                self.daftar_keranjang.add_widget(baris)
        self.total_label.text = f"[b]{rupiah(total)}[/b]"

    def cek_status(self):
        nama = self.input_cek.text.strip().lower()
        semua = list(reversed(api_get("/pesanan") or []))
        if nama:
            milik = [p for p in semua if p.get("nama", "").lower() == nama]
        elif self.pelanggan:
            milik = [p for p in semua if p.get("hp") == self.pelanggan["wa"]]
        else:
            milik = []
        self.daftar_pesanan.clear_widgets()
        if not milik:
            self.daftar_pesanan.add_widget(teks_label("Pesanan tidak ditemukan", GRAY, 15, False, 360, 32))
            return
        for p in reversed(milik):
            self.daftar_pesanan.add_widget(KartuPesanan(p))

    def buat_pesanan(self):
        if not self.keranjang:
            self.info.text = "[b]Keranjang kosong. Pilih menu di Beranda dulu ya[/b]"
            return None
        nama = self.input_nama.text.strip()
        alamat = self.input_alamat.text.strip()
        if not nama:
            self.info.text = "[b]Isi nama dulu ya[/b]"
            return None
        if not alamat:
            self.info.text = "[b]Isi alamat pengiriman dulu ya[/b]"
            return None
        items = [{"menu_id": MENU_ID[n], "jumlah": j} for n, j in self.keranjang.items()]
        tanggal = f"{self.input_tanggal.text.strip()} | {self.pilih_jam.text}"
        hasil, galat = api_post("/pesanan", {
            "nama": nama, "hp": self.input_wa.text.strip(), "alamat": alamat,
            "tanggal": tanggal, "items": items, "metode_bayar": self.pilih_bayar.text})
        if galat:
            self.info.text = f"[b]{galat}[/b]"
            return None
        pesanan = {"id": hasil["id"], "nama": nama, "wa": self.input_wa.text.strip(),
                   "alamat": alamat, "isi": hasil["isi"], "total": hasil["total"],
                   "tanggal": tanggal, "metode": self.pilih_bayar.text,
                   "status": hasil["status"], "pembayaran": hasil["pembayaran"]}
        self.keranjang = {}
        for daftar in self.label_jumlah.values():
            for lbl in daftar:
                lbl.text = "0"
        self.input_cek.text = nama
        self.segarkan()
        self.cek_status()
        return pesanan

    def checkout(self):
        if self.buat_pesanan():
            self.info.text = "[b]Pesanan berhasil dibuat[/b]"
            self.pindah("Pesanan")

    def pesan_via_wa(self):
        p = self.buat_pesanan()
        if not p:
            return
        teks = (f"Halo Ayam Bakar 313, saya {p['nama']} mau pesan: {p['isi']}. "
                f"Total {rupiah(p['total'])}. Alamat: {p['alamat']}. "
                f"Tanggal: {p['tanggal']}. Pembayaran: {p['metode']}.")
        nomor = NOMOR_DANA.replace("-", "")
        if nomor.startswith("0"):
            nomor = "62" + nomor[1:]
        webbrowser.open(f"https://wa.me/{nomor}?text={quote(teks)}")
        self.info.text = "[b]Pesanan dibuat, membuka WhatsApp[/b]"
        self.pindah("Pesanan")

    def pindah(self, nama):
        if nama == "Pesanan":
            self.cek_status()
        self.sm.current = nama
        for t, b in self.tombol_nav.items():
            b.color = MERAH if t == nama else GRAY
            b.bold = (t == nama)

AyamBakarApp().run()