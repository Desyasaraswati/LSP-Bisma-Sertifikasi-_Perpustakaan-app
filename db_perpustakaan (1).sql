-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: localhost
-- Generation Time: Mar 13, 2026 at 01:44 PM
-- Server version: 10.4.28-MariaDB
-- PHP Version: 8.2.4

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `db_perpustakaan`
--

-- --------------------------------------------------------

--
-- Table structure for table `buku`
--

CREATE TABLE `buku` (
  `id` int(11) NOT NULL,
  `judul` varchar(100) NOT NULL,
  `jenis` varchar(50) NOT NULL,
  `stok` int(11) NOT NULL,
  `penulis` varchar(100) DEFAULT '-',
  `penerbit` varchar(100) DEFAULT '-',
  `stok_rusak` int(11) DEFAULT 0,
  `stok_hilang` int(11) DEFAULT 0,
  `waktu_tambah` datetime DEFAULT current_timestamp(),
  `waktu_ditambahkan` datetime DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `buku`
--

INSERT INTO `buku` (`id`, `judul`, `jenis`, `stok`, `penulis`, `penerbit`, `stok_rusak`, `stok_hilang`, `waktu_tambah`, `waktu_ditambahkan`) VALUES
(1, 'Hello Bandung', 'Fiksi', 10, '', '', 2, 1, '2026-03-13 17:18:12', '2026-03-13 17:01:29'),
(2, 'Pura Lempuyang', 'Sejarah', 10, '', 'DISPARBUD Kabupaten Bangli', 0, 0, '2026-03-13 19:42:11', '2026-03-13 19:42:11'),
(3, 'Maling Kundang', 'Fiksi', 17, '', 'DISPARBUD', 0, 0, '2026-03-13 19:42:37', '2026-03-13 19:42:37'),
(4, 'Gatot Kaca', 'Sejarah', 9, '', '', 0, 0, '2026-03-13 19:42:53', '2026-03-13 19:42:53'),
(5, '4158 Mdpl', 'Fiksi', 18, '', '', 0, 0, '2026-03-13 19:43:20', '2026-03-13 19:43:20');

-- --------------------------------------------------------

--
-- Table structure for table `kategori`
--

CREATE TABLE `kategori` (
  `id` int(11) NOT NULL,
  `nama` varchar(50) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `kategori`
--

INSERT INTO `kategori` (`id`, `nama`) VALUES
(2, 'Fiksi'),
(1, 'Pelajaran'),
(3, 'Sejarah'),
(4, 'Teknologi');

-- --------------------------------------------------------

--
-- Table structure for table `peminjaman`
--

CREATE TABLE `peminjaman` (
  `id` int(11) NOT NULL,
  `nama_siswa` varchar(100) NOT NULL,
  `id_buku` int(11) NOT NULL,
  `status` varchar(20) DEFAULT 'Dipinjam',
  `waktu_pinjam` datetime DEFAULT current_timestamp(),
  `waktu_kembali` datetime DEFAULT NULL,
  `batas_kembali` datetime DEFAULT NULL,
  `diperpanjang` tinyint(4) NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `peminjaman`
--

INSERT INTO `peminjaman` (`id`, `nama_siswa`, `id_buku`, `status`, `waktu_pinjam`, `waktu_kembali`, `batas_kembali`, `diperpanjang`) VALUES
(1, 'Putra', 1, 'Dikembalikan', '2026-03-13 16:44:16', NULL, '2026-03-20 16:44:16', 0),
(2, 'Putra', 1, 'Dikembalikan', '2026-03-13 16:45:15', '2026-03-13 16:46:25', '2026-03-20 16:45:15', 0),
(3, 'Putra', 1, 'Dikembalikan', '2026-03-13 16:56:27', '2026-03-13 18:07:08', '2026-03-20 16:56:27', 0),
(4, 'Putra', 1, 'Dikembalikan', '2026-03-13 18:07:00', '2026-03-13 18:07:09', '2026-03-20 18:07:00', 0),
(5, 'Putra', 1, 'Dipinjam', '2026-03-13 18:07:02', NULL, '2026-03-20 18:07:02', 0);

-- --------------------------------------------------------

--
-- Table structure for table `siswa`
--

CREATE TABLE `siswa` (
  `id` int(11) NOT NULL,
  `username` varchar(100) NOT NULL,
  `password` varchar(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `siswa`
--

INSERT INTO `siswa` (`id`, `username`, `password`) VALUES
(1, 'Putra', '1234');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `buku`
--
ALTER TABLE `buku`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `judul` (`judul`);

--
-- Indexes for table `kategori`
--
ALTER TABLE `kategori`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `nama` (`nama`);

--
-- Indexes for table `peminjaman`
--
ALTER TABLE `peminjaman`
  ADD PRIMARY KEY (`id`),
  ADD KEY `id_buku` (`id_buku`);

--
-- Indexes for table `siswa`
--
ALTER TABLE `siswa`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `username` (`username`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `buku`
--
ALTER TABLE `buku`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT for table `kategori`
--
ALTER TABLE `kategori`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT for table `peminjaman`
--
ALTER TABLE `peminjaman`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- AUTO_INCREMENT for table `siswa`
--
ALTER TABLE `siswa`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `peminjaman`
--
ALTER TABLE `peminjaman`
  ADD CONSTRAINT `peminjaman_ibfk_1` FOREIGN KEY (`id_buku`) REFERENCES `buku` (`id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
