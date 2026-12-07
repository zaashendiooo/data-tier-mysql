import argparse
import random
from datetime import datetime, timedelta
from pathlib import Path
from faker import Faker

MENUS = [
    (1, 'Kopi Kenangan Mantan', 18000, 24000),
    (2, 'Americano', 15000, 18000),
    (3, 'Caramel Macchiato', 28000, 38000),
    (4, 'Dua Shot Iced Shaken', 24000, 30000),
    (5, 'Kopi Susu Black Aren', 20000, 26000),
    (6, 'Thai Tea', 18000, 22000),
    (7, 'Milo Dinosaurus', 20000, 27000),
    (8, 'Dutch Chocolate', 26000, 36000),
    (9, 'Freezy Kopi Kenangan Mantan', 28000, 34000),
    (10, 'Freezy Mocha Chip', 30000, 36000),
    (11, 'Roti Cokelat Klasik', 9000, 0),
    (12, 'Kenangan Toast Wagyu Sapi', 21000, 0),
]
TX_COLS = 'id,kode_transaksi,user_id,metode_pembayaran_id,nama_pelanggan,total_item,total_harga,jumlah_bayar,kembalian,status_pesanan,catatan,tanggal_transaksi,created_at,updated_at'
DETAIL_COLS = 'id,transaction_id,menu_id,nama_menu_snapshot,ukuran,suhu,harga_satuan,qty,subtotal,catatan_item'

def sql(value):
    if value is None:
        return 'NULL'
    if isinstance(value, int):
        return str(value)
    return "'" + str(value).replace('\\', '\\\\').replace("'", "''") + "'"

def row(*values):
    return '(' + ','.join(map(sql, values)) + ')'

def insert(f, table, cols, rows):
    f.write(f'INSERT INTO `{table}` ({cols}) VALUES\n')
    f.write(',\n'.join(rows) + ';\n')

def generate(count, output):
    random.seed(42)
    Faker.seed(42)
    fake = Faker('id_ID')
    names = [f'{fake.first_name()} {fake.last_name()}'[:100] for _ in range(10000)]
    start = datetime(2026, 1, 1)
    end = datetime(2026, 12, 7, 19, 0)
    seconds = int((end - start).total_seconds())
    with open(output, 'w', encoding='utf-8') as f:
        f.write('-- Dummy data: import only into empty transaction tables.\nUSE `compos_db`;\nSET NAMES utf8mb4;\nSET SESSION foreign_key_checks = 1;\n')
        for first in range(1, count + 1, 500):
            tx, details = [], []
            last = min(first + 499, count)
            for i in range(first, last + 1):
                date = (start + timedelta(seconds=random.randint(0, seconds))).strftime('%Y-%m-%d %H:%M:%S')
                total = items = 0
                for j, (mid, name, regular, large) in enumerate(random.sample(MENUS, 2)):
                    is_large = bool(large and random.random() < .3)
                    size = 'Large' if is_large else 'Regular'
                    temp = 'Ice' if mid in (4, 9, 10) else ('Hot' if mid >= 11 else random.choice(['Ice', 'Hot']))
                    price = large if is_large else regular
                    qty = random.randint(1, 3)
                    subtotal = price * qty
                    total += subtotal
                    items += qty
                    details.append(row((i-1)*2+j+1, i, mid, name, size, temp, price, qty, subtotal, None))
                method = random.choice([1, 2])
                paid = ((total + 9999)//10000)*10000 if method == 1 else total
                tx.append(row(i, f'DUMMY-2026-{i:06d}', 1, method, random.choice(names), items, total, paid, paid-total, 'Selesai', None, date, date, date))
            f.write('START TRANSACTION;\n')
            insert(f, 'transactions', TX_COLS, tx)
            insert(f, 'transaction_details', DETAIL_COLS, details)
            f.write('COMMIT;\n')
            if last % 50000 == 0 or last == count:
                print(f'{last:,}/{count:,} transaksi dibuat')
    print(f'Selesai: {Path(output).resolve()} ({count:,} transaksi, {count*2:,} detail)')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--count', type=int, default=500000)
    parser.add_argument('--output', default='transactions_data_500k.sql')
    args = parser.parse_args()
    if args.count < 1:
        parser.error('--count harus positif')
    generate(args.count, args.output)
