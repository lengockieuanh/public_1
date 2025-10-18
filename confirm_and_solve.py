import re

# Các hằng số từ server
ADMIN_NAME = "campus_admin_2025"
USERNAME_RE = re.compile(r"^[a-zA-Z0-9_]{1,200}$")

# Các hàm tiện ích
def bytes_to_long(b: bytes) -> int:
    return int.from_bytes(b, byteorder="big")

def long_to_bytes(n: int) -> bytes:
    if n == 0: return b'\x00'
    return n.to_bytes((n.bit_length() + 7) // 8, byteorder='big')

# --- Bước 1: Tìm và xác nhận cặp username ---
def find_the_pair():
    print("[+] Bắt đầu tìm cặp username (U1, U2)...")
    m_admin = bytes_to_long(ADMIN_NAME.encode('utf-8'))

    # Giả định U1 là ký tự đơn giản nhất
    u1 = "_"
    m1 = bytes_to_long(u1.encode('utf-8'))

    print(f"[*] Thử với U1 = '{u1}' (M1 = {m1})")

    # Kiểm tra xem M1 có phải là ước của M_admin không
    if m_admin % m1 == 0:
        print("[+] THÀNH CÔNG! M1 là một ước của M_admin.")
        m2 = m_admin // m1

        try:
            u2 = long_to_bytes(m2).decode('utf-8')
            print(f"[*] Decode M2 thành U2 = '{u2}'")

            # Kiểm tra U2 có hợp lệ không
            if USERNAME_RE.match(u2):
                print("\n[SUCCESS] Tìm thấy cặp username hoàn hảo!")
                print(f"  U1 = '{u1}'")
                print(f"  U2 = '{u2}'")
                # Xác minh lại lần cuối
                if bytes_to_long(u1.encode()) * bytes_to_long(u2.encode()) == m_admin:
                    print("[+] Xác minh thành công: M1 * M2 == M_admin.")
                    return u1, u2
                else:
                    print("[-] Lỗi xác minh! Có gì đó rất lạ.")
                    return None
            else:
                print(f"[-] U2 '{u2}' không phải là username hợp lệ.")
        except UnicodeDecodeError:
            print(f"[-] M2 không thể decode thành chuỗi UTF-8.")
    else:
        print("[-] M1 không phải là ước của M_admin.")

    return None

if __name__ == "__main__":
    find_the_pair()