import asyncio
import hashlib
import re

# --- Thông tin mục tiêu ---
HOST = "127.0.0.1"
PORT = 31337
ADMIN_NAME = "campus_admin_2025"

# --- Cặp username đã tìm thấy ---
U1 = "is"
U2 = "cool_and_secure"
FAKE_PASSWORD = "password123" # Mật khẩu không quan trọng

# --- Biến toàn cục để lưu kết quả ---
s1 = None
s2 = None

# --- Lớp tiện ích để giao tiếp với server ---
class Remote:
    def __init__(self, reader, writer):
        self.reader = reader
        self.writer = writer

    async def send(self, msg):
        """Gửi một lệnh đến server."""
        print(f"[C] > {msg}")
        self.writer.write((msg + "\n").encode())
        await self.writer.drain()

    async def recv_until(self, pattern):
        """Đọc cho đến khi gặp một mẫu (pattern) nhất định."""
        resp = await self.reader.readuntil(pattern.encode())
        print(f"[S] < {resp.decode(errors='ignore').strip()}")
        return resp.decode(errors='ignore').strip()

    async def recv_line(self):
        """Đọc một dòng từ server."""
        resp = await self.reader.readline()
        line = resp.decode(errors='ignore').strip()
        print(f"[S] < {line}")
        return line

async def solve_pow(r):
    """Giải bài toán Proof-of-Work."""
    print("[+] Bắt đầu giải Proof-of-Work...")
    await r.recv_until("prefix=")
    prefix_line = await r.recv_line()
    prefix = bytes.fromhex(prefix_line.split("=")[1])

    target_line = await r.recv_line()
    target = target_line.split("=")[1]

    await r.recv_until("Reply with: NONCE <hex>")

    nonce = 0
    while True:
        h = hashlib.sha256(prefix + nonce.to_bytes(8, 'big')).hexdigest()
        if h.startswith(target):
            print(f"[+] Tìm thấy nonce: {nonce.to_bytes(8, 'big').hex()}")
            await r.send(f"NONCE {nonce.to_bytes(8, 'big').hex()}")
            break
        nonce += 1

async def get_signature(r, username):
    """Đăng ký và đăng nhập để lấy chữ ký cho một username."""
    # Đăng ký
    await r.send(f"REGISTER {username} {FAKE_PASSWORD}")
    await r.recv_until("OK")

    # Đăng nhập
    await r.send(f"LOGIN {username} {FAKE_PASSWORD}")
    token_line = await r.recv_line()

    # Trích xuất chữ ký từ token
    parts = token_line.split("||")
    if len(parts) != 2:
        raise ValueError("Server không trả về token hợp lệ.")

    signature = int(parts[1])
    print(f"[+] Lấy được chữ ký cho '{username}': {signature}")
    return signature

async def main():
    print(f"[+] Kết nối đến {HOST}:{PORT}")
    reader, writer = await asyncio.open_connection(HOST, PORT)
    r = Remote(reader, writer)

    # Bỏ qua banner chào mừng ban đầu
    await r.recv_until("compatibility.\n")

    # Giải PoW nếu có
    # Trong môi trường cục bộ, POW_ZEROS không được đặt, nên nó sẽ bỏ qua.
    # Nhưng code vẫn xử lý để đảm bảo chạy được trên server thật.
    line1 = await r.recv_line()
    if "PROOF-OF-WORK" in line1:
        await solve_pow(r)
        # Đọc thêm banner sau khi giải PoW
        await r.recv_until("compatibility.\n")

    # Lấy chữ ký cho U1
    s1 = await get_signature(r, U1)

    # Lấy chữ ký cho U2
    s2 = await get_signature(r, U2)

    # Tính chữ ký giả mạo
    # Đây chính là mấu chốt của cuộc tấn công
    # sig(m1*m2) = sig(m1) * sig(m2) (mod n)
    # Vì server không cung cấp n, chúng ta giả định phép nhân không bị tràn (overflow)
    # Hoặc server không thực hiện phép mod n khi nhân chữ ký.
    # Trong CTF, thường thì phép nhân đơn giản là đủ.
    forged_sig = s1 * s2
    print(f"\n[+] Chữ ký giả mạo cho '{ADMIN_NAME}' đã được tạo: {forged_sig}")

    # Tạo token giả mạo
    forged_token = f"{ADMIN_NAME}||{forged_sig}"
    print(f"[+] Token giả mạo: {forged_token}")

    # Gửi token để lấy cờ
    print("\n[+] Gửi token giả mạo để lấy cờ...")
    await r.send(f"GETFLAG {forged_token}")

    # Đọc và in cờ
    flag = await r.recv_line()
    print("\n" + "="*40)
    print(f"  FLAG: {flag}")
    print("="*40)

    writer.close()
    await writer.wait_closed()

if __name__ == "__main__":
    asyncio.run(main())