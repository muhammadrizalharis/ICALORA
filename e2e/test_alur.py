"""Uji alur lengkap lewat peramban, terhadap aplikasi yang sedang berjalan.

ALAMAT, ADMIN, dan SANDI diisi oleh scripts/uji-alur.sh.
"""
import os
import re
import subprocess
from pathlib import Path

import pytest
from playwright.sync_api import Page, expect

ALAMAT = os.environ["ALAMAT"]
ADMIN, SANDI = os.environ["ADMIN"], os.environ["SANDI"]
SANDI_UJI = "kata-sandi-uji"
KLIEN = Path(__file__).resolve().parents[1] / "contoh" / "bandingkan.mjs"

SAMA = "Jeda dua menit setelah setiap pokok bahasan membuat siswa lebih mudah menulis ringkasan"
SUMBER = f"Pembuka dari sumber. {SAMA}. Penutup dari sumber."
TUGAS = f"""Pembuka tugas <img src=x onerror=alert(1)> yang lain. {SAMA}. Ini benar (Santoso, 2020; Dewi, 2018).

Daftar Pustaka

Santoso, B. (2020). Judul karangan. Penerbit Karangan.
"""


@pytest.fixture(autouse=True)
def tanpa_kesalahan(page: Page):
    """Tidak boleh ada kesalahan JavaScript atau pelanggaran CSP di halaman mana pun."""
    kesalahan = []
    page.on("pageerror", lambda e: kesalahan.append(str(e)))
    page.on("dialog", lambda d: (kesalahan.append(f"dialog: {d.message}"), d.dismiss()))
    page.on("console", lambda m: "Content Security Policy" in m.text and kesalahan.append(m.text))
    yield
    assert kesalahan == []


def masuk(page: Page, pengguna: str, sandi: str) -> None:
    page.goto(ALAMAT)
    page.get_by_label("Nama pengguna").fill(pengguna)
    page.get_by_label("Kata sandi").fill(sandi)
    page.get_by_role("button", name="Masuk", exact=True).click()


def daftar(page: Page, pengguna: str) -> None:
    page.goto(ALAMAT)
    page.get_by_role("button", name="Belum punya akun").click()
    page.get_by_label("Nama pengguna").fill(pengguna)
    page.get_by_label("Nama lengkap").fill("Pengguna Uji")
    page.get_by_label("Kata sandi").fill(SANDI_UJI)
    page.get_by_role("button", name="Daftar", exact=True).click()
    expect(page.get_by_role("link", name="Dasbor")).to_be_visible()


def buka(page: Page, menu: str) -> None:
    page.get_by_role("navigation").get_by_role("link", name=menu, exact=True).click()


def tempel(page: Page, judul: str, isi: str) -> None:
    buka(page, "Dokumen")
    page.get_by_role("button", name="Tempel teks").click()
    page.get_by_label("Judul", exact=True).fill(judul)
    page.get_by_label("Isi", exact=True).fill(isi)
    page.get_by_role("button", name="Simpan dokumen").click()
    expect(page.get_by_role("status")).to_contain_text("disimpan")
    expect(page.get_by_role("link", name=re.compile(judul))).to_be_visible()


def unggah(page: Page, *berkas: dict) -> None:
    buka(page, "Dokumen")
    page.get_by_role("button", name="Unggah berkas").click()
    page.get_by_label("Berkas .txt atau .md").set_input_files(list(berkas))
    page.get_by_role("button", name="Simpan dokumen").click()


def test_bandingkan_dan_unduh(page: Page, tmp_path: Path):
    daftar(page, "uji-banding")
    expect(page.get_by_role("link", name="Admin")).to_have_count(0)
    page.get_by_role("link", name="Tambah dokumen").click()
    page.get_by_label("Folder baru").fill("Bahan")
    page.get_by_role("button", name="Buat folder").click()
    expect(page.get_by_role("button", name=re.compile("Bahan"))).to_be_visible()
    unggah(page, {"name": "sumber.txt", "mimeType": "text/plain", "buffer": SUMBER.encode()})
    expect(page.get_by_role("status")).to_contain_text("1 berkas disimpan")
    unggah(page, {"name": "gambar.txt", "mimeType": "text/plain", "buffer": b"\x89PNG\x00\xff"})
    expect(page.get_by_role("alert")).to_contain_text("bukan teks UTF-8")
    tempel(page, "Tugas saya", TUGAS)

    buka(page, "Bandingkan")
    pilihan = page.get_by_label("Dokumen yang diperiksa")
    pilihan.select_option(pilihan.locator("option", has_text="Tugas saya").get_attribute("value"))
    page.get_by_role("checkbox", name=re.compile("^sumber")).check()
    page.get_by_role("button", name="Bandingkan", exact=True).click()
    page.get_by_role("button", name="Berikutnya").click(timeout=20_000)
    expect(page.get_by_text("Potongan 1 dari 1")).to_be_visible()
    for judul in ("Tugas saya", "sumber"):
        expect(page.get_by_role("group", name=f"Teks {judul}").locator("mark")).to_have_text(f"1{SAMA}")
    expect(page.get_by_text("<img src=x onerror=alert(1)>")).to_be_visible()

    with page.expect_download() as unduhan:
        page.get_by_role("link", name="Unduh HTML").click()
    berkas = tmp_path / "laporan.html"
    unduhan.value.save_as(berkas)
    page.goto(berkas.as_uri())
    expect(page.get_by_role("heading", name="Perbandingan: Tugas saya")).to_be_visible()
    expect(page.get_by_role("cell", name=SAMA)).to_have_count(2)


def test_periksa_sitasi_dan_gaya(page: Page):
    daftar(page, "uji-sitasi")
    tempel(page, "Tugas sitasi", TUGAS)
    buka(page, "Sitasi")
    page.get_by_role("combobox", name="Dokumen", exact=True).select_option(index=1)
    page.get_by_role("button", name="Periksa", exact=True).click()
    expect(page.get_by_role("listitem").filter(has_text="Dewi, 2018")).to_contain_text("Tidak ada di daftar pustaka", timeout=20_000)
    expect(page.get_by_text("Santoso, 2020", exact=True)).to_have_count(0)
    page.get_by_label("Tampilkan yang bermasalah saja").uncheck()
    expect(page.get_by_text("Santoso, 2020", exact=True)).to_be_visible()

    buka(page, "Dokumen")
    page.get_by_role("link", name=re.compile("Tugas sitasi")).click()
    page.get_by_role("button", name="Hitung gaya tulis").click()
    expect(page.get_by_text("Kata per kalimat")).to_be_visible(timeout=20_000)
    buka(page, "Dokumen")
    page.get_by_role("link", name=re.compile("Tugas sitasi")).click()
    page.get_by_role("button", name="Hapus dokumen").click()
    expect(page.get_by_text("2 laporan yang memakainya ikut terhapus")).to_be_visible()
    page.get_by_role("button", name="Ya, hapus").click()
    expect(page.get_by_text("Belum ada dokumen")).to_be_visible()
    buka(page, "Laporan")
    expect(page.get_by_text("Belum ada laporan")).to_be_visible()


def test_klien_terminal(page: Page, tmp_path: Path):
    daftar(page, "uji-klien")
    for nama, isi in (("tugas.md", TUGAS), ("sumber.txt", SUMBER)):
        (tmp_path / nama).write_text(isi, encoding="utf-8")
    perintah = ["node", str(KLIEN), "uji-klien", "tugas.md", "sumber.txt", "--alamat", ALAMAT, "--keluar", "hasil.md"]
    hasil = subprocess.run(perintah, input=f"{SANDI_UJI}\n", capture_output=True, text=True, cwd=tmp_path, timeout=60)
    assert hasil.returncode == 0, hasil.stderr
    assert "sama persis" in hasil.stdout and SAMA in (tmp_path / "hasil.md").read_text(encoding="utf-8")
    salah = subprocess.run(perintah, input="salah-sekali\n", capture_output=True, text=True, cwd=tmp_path, timeout=60)
    assert salah.returncode == 1 and "salah" in salah.stderr
    buka(page, "Dokumen")
    expect(page.get_by_text("Belum ada dokumen")).to_be_visible()


def test_admin_mengatur_batas_dan_menonaktifkan_akun(page: Page):
    daftar(page, "uji-nonaktif")
    page.get_by_role("button", name="Keluar").click()
    masuk(page, ADMIN, SANDI)
    buka(page, "Admin")
    page.get_by_label("Dokumen per orang").fill("40")
    page.get_by_role("button", name="Simpan batas").click()
    expect(page.get_by_role("status")).to_contain_text("langsung berlaku")

    baris = page.get_by_role("listitem").filter(has_text="uji-nonaktif · sejak")
    baris.get_by_role("button", name="Nonaktifkan").click()
    expect(baris.get_by_role("button", name="Aktifkan", exact=True)).to_be_visible()
    page.get_by_role("button", name="Keluar").click()
    masuk(page, "uji-nonaktif", SANDI_UJI)
    expect(page.get_by_role("alert")).to_contain_text("salah")


def test_hapus_akun_sendiri(page: Page):
    daftar(page, "uji-hapus")
    buka(page, "Akun")
    page.get_by_label("Kata sandi untuk menghapus akun").fill(SANDI_UJI)
    page.get_by_role("button", name="Hapus akun saya").click()
    page.get_by_role("button", name="Ya, hapus").click()
    expect(page.get_by_role("button", name="Masuk", exact=True)).to_be_visible()


def test_dengan_papan_ketik(page: Page):
    page.goto(ALAMAT)
    page.get_by_label("Nama pengguna").focus()
    page.keyboard.type(ADMIN)
    page.keyboard.press("Tab")
    page.keyboard.type(SANDI)
    page.keyboard.press("Enter")
    tautan = page.get_by_role("navigation").get_by_role("link", name="Bantuan")
    expect(tautan).to_be_visible()
    for _ in range(15):
        page.keyboard.press("Tab")
        if tautan.evaluate("e => e === document.activeElement"):
            break
    page.keyboard.press("Enter")
    expect(page.get_by_role("heading", name="Pertanyaan umum")).to_be_visible()


@pytest.mark.parametrize("lebar", [360, 768, 1280])
def test_tidak_ada_yang_keluar_layar(page: Page, lebar: int):
    page.set_viewport_size({"width": lebar, "height": 800})
    masuk(page, ADMIN, SANDI)
    expect(page.get_by_role("link", name="Dasbor")).to_be_visible()
    if lebar == 360:
        panjang = "x" * 119
        tempel(page, panjang, f"{'panjang' * 60} {SAMA}")
        tempel(page, "y" * 119, f"{'lain' * 60} {SAMA}")
        buka(page, "Bandingkan")
        page.get_by_label("Dokumen yang diperiksa").select_option(index=1)
        page.get_by_role("checkbox", name=panjang).check()
        page.get_by_role("button", name="Bandingkan", exact=True).click()
        expect(page.get_by_role("button", name="Berikutnya")).to_be_visible(timeout=20_000)
        assert page.evaluate("document.documentElement.scrollWidth - innerWidth") <= 0, "laporan"
    for menu in ("Dasbor", "Dokumen", "Bandingkan", "Sitasi", "Laporan", "Admin", "Akun", "Bantuan"):
        buka(page, menu)
        page.wait_for_timeout(300)
        assert page.evaluate("document.documentElement.scrollWidth - innerWidth") <= 0, menu
        tanpa_label = page.evaluate("[...document.querySelectorAll('input,select,textarea')].filter(e => !e.labels.length).length")
        assert tanpa_label == 0, menu
