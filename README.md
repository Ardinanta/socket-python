# 📖 DOKUMENTASI APLIKASI CHAT MULTI-CLIENT

## 1. Deskripsi Singkat

Aplikasi chat berbasis **TCP/IP Socket** yang mendukung banyak pengguna secara bersamaan menggunakan **Python** dengan library `socket` dan `threading`.

| Komponen | Teknologi |
|----------|-----------|
| Bahasa | Python 3.x |
| Protokol | TCP/IP |
| Port | 5000 |

---

## 2. Fitur Utama

### Client
- ✅ Broadcast pesan ke semua user
- ✅ Private message ke user tertentu
- ✅ Ganti username
- ✅ Lihat user online

### Server (Admin)
- ✅ Lihat semua user online
- ✅ Kirim pesan ke user tertentu
- ✅ Broadcast pengumuman
- ✅ Kick user
- ✅ Shutdown server

---

## 3. Command

### Command Client
| Command | Contoh | Fungsi |
|---------|--------|--------|
| `<pesan>` | `Halo!` | Broadcast ke semua |
| `@user pesan` | `@Budi Hi!` | Private message |
| `/name nama` | `/name Andi` | Ganti username |
| `/list` | `/list` | Lihat user online |
| `/help` | `/help` | Bantuan |
| `/exit` | `/exit` | Keluar |

### Command Server
| Command | Contoh | Fungsi |
|---------|--------|--------|
| `/list` | `/list` | Lihat user online |
| `send user pesan` | `send Andi Hi!` | Kirim ke user |
| `broadcast pesan` | `broadcast Info!` | Kirim ke semua |
| `kick user` | `kick Andi` | Kick user |
| `shutdown` | `shutdown` | Matikan server |

---

## 5. Arsitektur

```
       ┌──────────┐
       │  SERVER  │ (Port 5000)
       └────┬─────┘
            │
   ┌────────┼────────┐
   │        │        │
   ▼        ▼        ▼
┌──────┐ ┌──────┐ ┌──────┐
│Client│ │Client│ │Client│
│   1  │ │   2  │ │   3  │
└──────┘ └──────┘ └──────┘
```

- Server menggunakan **multi-threading**
- Setiap client ditangani thread terpisah
- Komunikasi menggunakan protokol **TCP**

---

## 6. Contoh Penggunaan

### Broadcast
```
[Andi]: Halo semua!
→ Semua user menerima: [14:30:25] Andi: Halo semua!
```

### Private Message
```
[Andi]: @Budi Halo pribadi
→ Hanya Budi menerima: [14:30:25] [Private dari Andi]: Halo pribadi
```

### Ganti Nama
```
[Andi]: /name AndiGanteng
→ Semua user menerima: Andi berganti nama menjadi AndiGanteng
```

---
