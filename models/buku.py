from abc import ABC, abstractmethod

# 1. Interface (menggunakan Abstract Base Class di Python)
class AturanPinjam(ABC):
    @abstractmethod
    def cek_ketersediaan(self):
        pass

# 2. Class Utama dengan Access Modifier (Encapsulation)
class Buku(AturanPinjam):
    def __init__(self, judul, jenis, stok):
        self.judul = judul       # Public property
        self._jenis = jenis      # Protected property
        self.__stok = stok       # Private property

    # Getter & Setter untuk property private
    def get_stok(self):
        return self.__stok

    def set_stok(self, stok_baru):
        self.__stok = stok_baru

    # Polymorphism (Override dari Interface)
    def cek_ketersediaan(self):
        return self.__stok > 0

    def info_buku(self):
        return f"Buku: {self.judul} | Jenis: {self._jenis} | Stok: {self.__stok}"

# 3. Inheritance (Pewarisan)
class BukuDigital(Buku):
    def __init__(self, judul, jenis, stok, ukuran_file):
        super().__init__(judul, jenis, stok)
        self.ukuran_file = ukuran_file
    
    # Polymorphism (Override method dari parent)
    def info_buku(self):
        return f"[DIGITAL] {self.judul} | Jenis: {self._jenis} | Ukuran: {self.ukuran_file}MB"