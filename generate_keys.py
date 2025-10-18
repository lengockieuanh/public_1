from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization

# Tạo khóa riêng RSA mới
private_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048,
)

# Lấy các thành phần của khóa
private_numbers = private_key.private_numbers()
public_numbers = private_key.public_key().public_numbers()

# Các giá trị n, e, d cần thiết cho secret.py
key_n = public_numbers.n
key_e = public_numbers.e
key_d = private_numbers.d

# In ra các giá trị để có thể copy-paste vào secret.py
print(f"key_n = {key_n}")
print(f"key_e = {key_e}")
print(f"key_d = {key_d}")
print(f"\n# Độ dài bit của n: {key_n.bit_length()}")