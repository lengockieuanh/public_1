import re

ADMIN_NAME = "campus_admin_2025"
USERNAME_RE = re.compile(r"^[a-zA-Z0-9_]{1,200}$")

def bytes_to_long(b: bytes) -> int:
    return int.from_bytes(b, byteorder="big")

def long_to_bytes(n: int) -> bytes:
    if n == 0: return b'\x00'
    return n.to_bytes((n.bit_length() + 7) // 8, byteorder='big')

def find_factor_pair_prefix():
    m_admin = bytes_to_long(ADMIN_NAME.encode('utf-8'))
    print(f"[+] Giá trị số của admin '{ADMIN_NAME}': {m_admin}")

    # Lặp qua tất cả các tiền tố (prefix) của admin_name
    for i in range(1, len(ADMIN_NAME)):
        u1 = ADMIN_NAME[:i]
        print(f"\n[*] Đang thử với tiền tố U1 = '{u1}'")

        if not USERNAME_RE.match(u1):
            print(f"[-] Tiền tố '{u1}' không phải username hợp lệ. Bỏ qua.")
            continue

        m1 = bytes_to_long(u1.encode('utf-8'))

        if m_admin % m1 == 0:
            print(f"[+] Tìm thấy ước tiềm năng! M1={m1}")
            m2 = m_admin // m1

            try:
                u2_bytes = long_to_bytes(m2)
                u2 = u2_bytes.decode('utf-8')
                print(f"[+] Decode M2 thành U2 = '{u2}'")

                if USERNAME_RE.match(u2):
                    print(f"\n[SUCCESS] Tìm thấy cặp username hoàn hảo!")
                    print(f"  U1 = '{u1}'")
                    print(f"  U2 = '{u2}'")
                    return u1, u2
                else:
                    print(f"[-] U2 '{u2}' không phải là username hợp lệ.")
            except UnicodeDecodeError:
                print(f"[-] M2 không thể decode thành chuỗi UTF-8.")

    print("\n[-] Không tìm thấy cặp nào từ các tiền tố.")
    return None

if __name__ == "__main__":
    find_factor_pair_prefix()