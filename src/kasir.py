import os
import csv
import random
from datetime import datetime

class HashTable:
    def __init__(self, size=10):
        self.size = size
        self.buckets = [[] for _ in range(size)]
        self.count = 0

        self.p = 109345121
        self.a = random.randint(1, self.p - 1)
        self.b = random.randint(0, self.p - 1)

    def _hash(self, key: str) -> int:
        h = 0
        for char in key:
            h = h * 31 + ord(char)
        return h

    def _compression(self, hash_value):
        return ((self.a * hash_value + self.b) % self.p) % self.size

    def _get_index(self, key):
        hash_value = self._hash(key)
        return self._compression(hash_value)

    def insert(self, kode: str, val: dict):
        idx = self._get_index(kode)
        bucket = self.buckets[idx]

        for i, slot in enumerate(bucket):
            if slot[0] == kode:
                bucket[i] = (kode, val)
                return

        bucket.append((kode, val))
        self.count += 1

    def get(self, kode: str):
        idx = self._get_index(kode)
        bucket = self.buckets[idx]

        for slot in bucket:
            if slot[0] == kode:
                return slot[1]
        return None

    def delete(self, kode: str):
        idx = self._get_index(kode)
        bucket = self.buckets[idx]

        for i, slot in enumerate(bucket):
            if slot[0] == kode:
                bucket.pop(i)
                self.count -= 1
                return True
        return False

    def update_stok(self, kode: str, jumlah: int) -> bool:
        idx = self._get_index(kode)
        bucket = self.buckets[idx]

        for slot in bucket:
            if slot[0] == kode:
                item = slot[1]

                if item['stok'] + jumlah < 0:
                    print(f"Stok {kode} tidak mencukupi (tersisa {item['stok']})")
                    return False

                item['stok'] += jumlah
                print(f"Stok {item['nama']} berhasil diupdate. Stok sekarang: {item['stok']}")
                return True

        return False

    def tampilkan_semua(self):
        semua = []
        for bucket in self.buckets:
            for slot in bucket:
                kode_produk = slot[0]
                detail_barang = slot[1]

                semua.append({
                    'kode': kode_produk,
                    'nama': detail_barang['nama'],
                    'harga': detail_barang['harga'],
                    'stok': detail_barang['stok']
                })

        semua.sort(key=lambda x: x['nama'])

        print(f"\n{'KODE':<8} {'NAMA PRODUK':<25} {'HARGA':>12} {'STOK':>6}")
        print("-" * 55)
        for item in semua:
            print(f"{item['kode']:<8} {item['nama']:<27} Rp {item['harga']:>7,} {item['stok']:>6}")
        print(f"\nTotal produk: {self.count}")

    def load_dari_csv(self, filepath: str):
        if not os.path.exists(filepath):
            print(f"[!] File {filepath} tidak ditemukan.")
            return

        with open(filepath, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)

            for row in reader:
                kode = row['kode'].upper().strip()
                detail_barang = {
                    'nama': row['nama'],
                    'harga': int(row['harga']),
                    'stok': int(row['stok'])
                }

                self.insert(kode, detail_barang)

class Stack: 
    def __init__(self):
        self._data = []
 
    def push(self, item):
        self._data.append(item)
 
    def pop(self):
        if self.is_empty():
            raise IndexError("Stack kosong — tidak ada item untuk di-undo")
        return self._data.pop()
 
    def peek(self):
        if self.is_empty():
            return None
        return self._data[-1]
 
    def is_empty(self) -> bool:
        return len(self._data) == 0
 
    def size(self) -> int:
        return len(self._data)
 
    def to_list(self) -> list:
        return list(self._data)
 
class Keranjang:
    def __init__(self, katalog: HashTable):
        self.katalog = katalog
        self.stack = Stack()
        self.no_transaksi = self._generate_no()
 
    def _generate_no(self) -> str:
        return "TRX-" + datetime.now().strftime("%Y%m%d%H%M%S")
 
    def tambah_item(self, kode: str, qty: int = 1):
        hasil = self.katalog.get(kode.upper())
        if hasil is None:
            print(f"  [!] Kode '{kode}' tidak ditemukan di katalog.")
            return False
        
        nama = hasil['nama']
        harga = hasil['harga']
        stok = hasil['stok']

        if stok < qty:
            print(f"  [!] Stok {nama} tidak mencukupi (tersisa {stok}).")
            return False
        self.stack.push({
            'kode': kode.upper(),
            'nama': nama,
            'harga': harga,
            'qty': qty,
            'subtotal': harga * qty
        })
        print(f"  [+] {nama} x{qty} = Rp {harga * qty:,}")
        return True
 
    def undo(self):
        if self.stack.is_empty():
            print("  [!] Keranjang sudah kosong.")
            return
        item = self.stack.pop()
        print(f"  [-] Undo: '{item['nama']}' x{item['qty']} dihapus dari keranjang.")
        
    def lihat_keranjang(self):
        items = self.stack.to_list()
        if not items:
            print("  Keranjang kosong.")
            return
        print(f"\n  {'No':<4} {'Produk':<22} {'Qty':>4} {'Harga':>10} {'Subtotal':>12}")
        print("  " + "-" * 56)
        for i, item in enumerate(items, 1):
            print(f"  {i:<4} {item['nama']:<22} {item['qty']:>4} "
                  f"Rp {item['harga']:>7,} Rp {item['subtotal']:>9,}")
 
    def hitung_total(self) -> int:
        return sum(item['subtotal'] for item in self.stack.to_list())
 
    def proses_bayar(self, uang_bayar: int) -> dict:
        total = self.hitung_total()
        if self.stack.is_empty():
            raise ValueError("Keranjang kosong, tidak bisa diproses.")
        if uang_bayar < total:
            raise ValueError(f"Uang kurang. Total: Rp {total:,} | Dibayar: Rp {uang_bayar:,}")

        for item in self.stack.to_list():
            self.katalog.update_stok(item['kode'], -item['qty'])
        return {
            'no': self.no_transaksi,
            'waktu': datetime.now(),
            'items': self.stack.to_list(),
            'total': total,
            'bayar': uang_bayar,
            'kembalian': uang_bayar - total
        }
 
class TransaksiNode:
    def __init__(self, data: dict):
        self.data = data
        self.next = None
 
class RiwayatTransaksi:
    def __init__(self):
        self.head = None
        self.tail = None
        self.jumlah = 0
 
    def tambah(self, data: dict):
        node = TransaksiNode(data)
        if self.tail is None:
            self.head = self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self.jumlah += 1
 
    def buat_struk(self, data: dict) -> str:
        waktu = data['waktu']
        lines = [
            "=" * 36,
            "  WARUNG JAWA",
            "=" * 36,
            f"No. Transaksi : {data['no']}",
            f"Tanggal       : {waktu.strftime('%d %B %Y')}",
            f"Jam           : {waktu.strftime('%H:%M:%S')}",
            "-" * 36,
        ]
        for item in data['items']:
            lines.append(f"{item['nama']}")
            lines.append(f"  {item['qty']:>3} x Rp {item['harga']:>7,} = Rp {item['subtotal']:>8,}")
        lines += [
            "-" * 36,
            f"{'Total':<20} Rp {data['total']:>9,}",
            f"{'Tunai':<20} Rp {data['bayar']:>9,}",
            f"{'Kembalian':<20} Rp {data['kembalian']:>9,}",
            "=" * 36,
            "  Terima kasih sudah berbelanja!",
            "=" * 36,
        ]
        return "\n".join(lines)
 
    def simpan_struk(self, data: dict):
        teks = self.buat_struk(data)
        print("\n" + teks)
        nama_file = f"struk_{data['no']}.txt"
        with open(nama_file, 'w', encoding='utf-8') as f:
            f.write(teks)
        print(f"\n  [OK] Struk disimpan ke '{nama_file}'")
 
    def laporan_harian(self):
        if self.head is None:
            print("  Belum ada transaksi hari ini.")
            return
        
        omset = 0
        penjualan = {}
        current = self.head

        while current:
            transaksi = current.data
            omset += transaksi['total']

            for item in transaksi['items']:
                kode = item['kode']

                if kode not in penjualan:
                    penjualan[kode] = {
                        'nama' : item['nama'],
                        'qty' : 0,
                        'pendapatan' : 0
                        }
                    
                penjualan[kode]['qty'] += item['qty']
                penjualan[kode]['pendapatan'] += item['subtotal']

            current = current.next

        print('='*30)
        print('LAPORAN HARIAN WARUNG JAWA')
        print(datetime.now().strftime("%d %B %Y"))
        print('=' * 30)
        print(f'Banyak transaksi penjualan : {self.jumlah}')
        print(f'Total omset warung jawa : Rp {omset:,}')
        print('=' * 30)

        print('\nProduk Terjual')

        terjual = sorted(
            penjualan.values(),
            key=lambda x: x['qty'],
        )

        for produk in terjual:
            print(
                f"{produk['nama']:<25}"
                f"{produk['qty']:>4} pcs "
                f"Rp {produk['pendapatan']:,}"
            )

        print("="*30)
    
def jalankan_menu(katalog: HashTable, riwayat: RiwayatTransaksi):
    while True:
        print("\n" + "=" * 40)
        print("  WARUNG JAWA MINIMARKET")
        print("=" * 40)
        print("  [1] Transaksi baru")
        print("  [2] Lihat katalog produk")
        print("  [3] Laporan harian")
        print("  [0] Keluar")
        print("=" * 40)
        pilihan = input("  Pilih menu: ").strip()
 
        if pilihan == '1':
            sesi_transaksi(katalog, riwayat)
        elif pilihan == '2':
            katalog.tampilkan_semua()
        elif pilihan == '3':
            riwayat.laporan_harian()
        elif pilihan == '0':
            print("\n  Sampai jumpa!\n")
            break
        else:
            print("  [!] Pilihan tidak valid.")
 
 
def sesi_transaksi(katalog: HashTable, riwayat: RiwayatTransaksi):
    keranjang =  Keranjang(katalog)
    print(f"\n  Transaksi baru: {keranjang.no_transaksi}")
 
    while True:
        print("\n  [S] Scan barang  [U] Undo  [K] Lihat keranjang  [B] Bayar  [X] Batal")
        aksi = input("  > ").strip().upper()
 
        if aksi == 'S':
            kode = input("    Kode barang: ").strip()
            qty_input = input("    Jumlah [1]: ").strip()
            qty = int(qty_input) if qty_input.isdigit() else 1
            keranjang.tambah_item(kode, qty)
 
        elif aksi == 'U':
            keranjang.undo()
 
        elif aksi == 'K':
            keranjang.lihat_keranjang()
            print(f"\n  Total sementara: Rp {keranjang.hitung_total():,}")
 
        elif aksi == 'B':
            if keranjang.stack.is_empty():
                print("  [!] Keranjang masih kosong.")
                continue
            keranjang.lihat_keranjang()
            print(f"\n  Total yang harus dibayar: Rp {keranjang.hitung_total():,}")
            try:
                bayar = int(input("  Uang yang diterima: Rp ").replace(',', '').replace('.', ''))
                data_trx = keranjang.proses_bayar(bayar)
                riwayat.simpan_struk(data_trx)
                riwayat.tambah(data_trx)
                break
            except ValueError as e:
                print(f"  [!] {e}")
 
        elif aksi == 'X':
            print("  Transaksi dibatalkan.")
            break
 

katalog = HashTable(size=200)
katalog.load_dari_csv('500_Daftar Produk.csv')
riwayat = RiwayatTransaksi()
jalankan_menu(katalog, riwayat)
