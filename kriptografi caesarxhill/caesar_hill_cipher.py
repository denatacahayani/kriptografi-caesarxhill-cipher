import streamlit as st
import numpy as np
import string

# --- KONSTANTA & SETUP ---
ALPHABET = string.ascii_uppercase  # 'A', 'B', ..., 'Z'
ALPHABET_SIZE = len(ALPHABET)      # 26

# --- BAGIAN I: FUNGSI BACKEND UTAMA ---

# Fungsi Utilitas Matematika
def mod_inverse(a, m):
    """Menghitung invers perkalian modular (a^-1 mod m)"""
    for x in range(1, m):
        if (a * x) % m == 1:
            return x
    return None

def matrix_mod_inverse(matrix, modulus):
    """Menghitung invers matriks modular (untuk dekripsi Hill Cipher)"""
    # Hanya mendukung matriks 2x2 untuk kemudahan
    if matrix.shape != (2, 2):
        st.error("Hill Cipher saat ini hanya mendukung matriks kunci 2x2.")
        return None

    a, b = matrix[0, 0], matrix[0, 1]
    c, d = matrix[1, 0], matrix[1, 1]

    # Hitung Determinan
    det = (a * d - b * c) % modulus
    if det < 0:
        det += modulus

    # Hitung Invers Modular Determinan
    det_inv = mod_inverse(det, modulus)

    if det_inv is None:
        st.error(f"Determinan matriks kunci ({det}) tidak memiliki invers modular (mod {modulus}). Kunci tidak valid!")
        return None

    # Hitung Matriks Adjugate * det_inv (mod modulus)
    adjugate = np.array([[d, -b], [-c, a]]) % modulus
    inv_matrix = (det_inv * adjugate) % modulus

    return inv_matrix.astype(int)

# --- FUNGSI CIPHER PERORANGAN ---

def caesar_cipher(text, shift, mode='encrypt'):
    """Melakukan Enkripsi atau Dekripsi Caesar Cipher."""
    result = ""
    # Menentukan arah geseran
    final_shift = shift if mode == 'encrypt' else -shift
    
    for char in text.upper():
        if char in ALPHABET:
            # Dapatkan indeks (0-25)
            old_index = ALPHABET.index(char)
            # Hitung indeks baru
            new_index = (old_index + final_shift) % ALPHABET_SIZE
            # Tambahkan karakter baru
            result += ALPHABET[new_index]
        else:
            # Pertahankan karakter non-alfabet
            result += char
    return result

def hill_cipher_encrypt(plaintext, key_matrix):
    """Melakukan Enkripsi Hill Cipher."""
    key_size = key_matrix.shape[0]
    # Hapus spasi dan ubah ke huruf besar
    text = "".join(filter(str.isalpha, plaintext.upper()))

    # Pad teks jika panjangnya tidak kelipatan key_size
    if len(text) % key_size != 0:
        text += 'X' * (key_size - (len(text) % key_size))

    ciphertext = ""
    
    # Proses blok per blok
    for i in range(0, len(text), key_size):
        block = text[i:i + key_size]
        
        # Konversi blok teks ke vektor numerik
        p_vector = np.array([ALPHABET.index(char) for char in block])

        # Enkripsi: E = K * P mod 26
        c_vector = np.dot(key_matrix, p_vector) % ALPHABET_SIZE
        
        # Konversi vektor numerik kembali ke teks
        ciphertext += "".join([ALPHABET[val] for val in c_vector])
        
    return ciphertext

def hill_cipher_decrypt(ciphertext, key_matrix):
    """Melakukan Dekripsi Hill Cipher."""
    key_size = key_matrix.shape[0]
    
    # Hitung invers matriks kunci modular
    inv_matrix = matrix_mod_inverse(key_matrix, ALPHABET_SIZE)
    if inv_matrix is None:
        return None # Matriks tidak dapat didekripsi

    plaintext = ""
    
    # Proses blok per blok
    for i in range(0, len(ciphertext), key_size):
        block = ciphertext[i:i + key_size]
        
        # Konversi blok ciphertext ke vektor numerik
        c_vector = np.array([ALPHABET.index(char) for char in block])

        # Dekripsi: P = K_inv * C mod 26
        p_vector = np.dot(inv_matrix, c_vector) % ALPHABET_SIZE
        
        # Konversi vektor numerik kembali ke teks
        plaintext += "".join([ALPHABET[val] for val in p_vector])
        
    return plaintext

# --- FUNGSI HYBRID (KOMBINASI) ---

def hybrid_encrypt(plaintext, caesar_shift, hill_key_matrix):
    """Langkah 1: Caesar -> Langkah 2: Hill"""
    # Langkah 1: Enkripsi Caesar
    caesar_encrypted = caesar_cipher(plaintext, caesar_shift, 'encrypt')
    
    # Langkah 2: Enkripsi Hill
    final_ciphertext = hill_cipher_encrypt(caesar_encrypted, hill_key_matrix)
    
    return final_ciphertext

def hybrid_decrypt(ciphertext, caesar_shift, hill_key_matrix):
    """Langkah 1: Hill Dekripsi -> Langkah 2: Caesar Dekripsi"""
    # Langkah 1: Dekripsi Hill
    hill_decrypted = hill_cipher_decrypt(ciphertext, hill_key_matrix)
    
    if hill_decrypted is None:
        return None # Gagal karena matriks kunci Hill tidak valid
        
    # Langkah 2: Dekripsi Caesar
    final_plaintext = caesar_cipher(hill_decrypted, caesar_shift, 'decrypt')
    
    # Mengembalikan teks dalam format aslinya (misalnya, menghilangkan padding 'X')
    return final_plaintext.rstrip('X')

# --- BAGIAN II: ANTARMUKA STREAMLIT ---

st.set_page_config(layout="wide", page_title="Caesar-Hill Hybrid Cipher")

st.title("🛡️ Caesar-Hill Hybrid Cipher")
st.markdown("Implementasi kombinasi dua cipher: **Caesar** (geseran) diikuti **Hill** (matriks).")

# Sidebar untuk Input Kunci
with st.sidebar:
    st.header("🔑 Pengaturan Kunci Hybrid")

    # Kunci Caesar (Geseran)
    st.subheader("1. Kunci Caesar (Shift)")
    caesar_shift = st.slider("Nilai Geseran (Shift Key):", 1, 25, 3)
    st.info(f"Caesar Shift: **{caesar_shift}**")

    # Kunci Hill (Matriks)
    st.subheader("2. Kunci Hill (Matriks 2x2)")
    st.markdown("Masukkan 4 nilai untuk matriks 2x2 (hanya angka 0-25).")

    # Input Matriks Kunci Hill
    col1, col2 = st.columns(2)
    with col1:
        k1 = st.number_input("K[0,0]", min_value=0, max_value=25, value=6)
        k3 = st.number_input("K[1,0]", min_value=0, max_value=25, value=11)
    with col2:
        k2 = st.number_input("K[0,1]", min_value=0, max_value=25, value=23)
        k4 = st.number_input("K[1,1]", min_value=0, max_value=25, value=4)

    # Membangun Matriks Kunci Hill
    try:
        hill_key_matrix = np.array([[k1, k2], [k3, k4]])
        st.code(f"Matriks Kunci Hill:\n{hill_key_matrix}")
        
        # Cek Validitas Kunci Hill
        det = (k1 * k4 - k2 * k3) % ALPHABET_SIZE
        if det < 0: det += ALPHABET_SIZE
        det_inv = mod_inverse(det, ALPHABET_SIZE)

        if det_inv is None:
             st.error("❌ Matriks Kunci Tidak Valid untuk Dekripsi (Determinan tidak memiliki invers).")
        else:
             st.success("✅ Matriks Kunci Valid.")

    except Exception as e:
        st.error(f"Gagal memproses matriks kunci: {e}")
        hill_key_matrix = None # Nonaktifkan proses jika ada error

# --- KONTEN UTAMA (ENKRIPSI DAN DEKRIPSI) ---
col_enc, col_dec = st.columns(2)

# --- Kolom ENKRIPSI ---
with col_enc:
    st.header("🔒 Proses Enkripsi")
    
    plaintext = st.text_area("Teks Asli (Plaintext):", "INI RAHASIA BESAR")
    
    if st.button("Lakukan Enkripsi Hybrid", key="encrypt_btn", type="primary") and hill_key_matrix is not None and det_inv is not None:
        try:
            # 1. ENKRIPSI CAESAR
            caesar_result = caesar_cipher(plaintext, caesar_shift, 'encrypt')
            st.markdown(f"**Teks Setelah Caesar ({caesar_shift}):** `{caesar_result}`")

            # 2. ENKRIPSI HILL
            final_ciphertext = hybrid_encrypt(plaintext, caesar_shift, hill_key_matrix)
            
            st.subheader("✅ Hasil Ciphertext Hybrid")
            st.code(final_ciphertext)
            st.success("Enkripsi Hybrid Berhasil!")
            
            # Simpan hasil ke session state agar bisa langsung dipakai di dekripsi
            st.session_state['last_ciphertext'] = final_ciphertext

        except ValueError as e:
            st.error(f"Error pada enkripsi: Pastikan hanya menggunakan huruf A-Z. Error: {e}")
        except Exception as e:
            st.error(f"Terjadi kesalahan yang tidak terduga: {e}")
    elif st.button("Lakukan Enkripsi Hybrid", key="disabled_enc", disabled=True):
        pass # Placeholder untuk tombol yang dinonaktifkan

# --- Kolom DEKRIPSI ---
with col_dec:
    st.header("🔓 Proses Dekripsi")
    
    # Ambil hasil terakhir dari enkripsi (jika ada)
    default_ciphertext = st.session_state.get('last_ciphertext', "MASUKKAN_CIPHERTEXT_DISINI")
    ciphertext_input = st.text_area("Teks Terenkripsi (Ciphertext):", default_ciphertext)
    
    if st.button("Lakukan Dekripsi Hybrid", key="decrypt_btn", type="primary") and hill_key_matrix is not None and det_inv is not None:
        if ciphertext_input:
            try:
                # 1. DEKRIPSI HILL
                hill_decrypted_text = hill_cipher_decrypt(ciphertext_input, hill_key_matrix)
                
                if hill_decrypted_text is not None:
                    st.markdown(f"**Teks Setelah Hill Dekripsi:** `{hill_decrypted_text}`")
                    
                    # 2. DEKRIPSI CAESAR
                    final_plaintext = hybrid_decrypt(ciphertext_input, caesar_shift, hill_key_matrix)
                
                    st.subheader("✅ Hasil Plaintext Akhir")
                    st.code(final_plaintext)
                    st.success("Dekripsi Hybrid Berhasil!")
                else:
                    st.error("Dekripsi Gagal: Matriks kunci Hill tidak valid.")

            except Exception as e:
                st.error(f"Gagal melakukan dekripsi: {e}. Pastikan ciphertext memiliki panjang yang merupakan kelipatan 2.")
        else:
            st.warning("Masukkan ciphertext untuk didekripsi.")
    elif st.button("Lakukan Dekripsi Hybrid", key="disabled_dec", disabled=True):
        pass # Placeholder untuk tombol yang dinonaktifkan

st.markdown("---")
st.subheader("💡 Catatan Penting")
st.markdown("""
1.  **Hanya Huruf:** Implementasi ini hanya memproses huruf alfabet (A-Z) dan mengabaikan angka atau spasi saat enkripsi Hill. Semua output akan berupa huruf besar.
2.  **Hill Cipher Matriks 2x2:** Hill Cipher yang digunakan disederhanakan untuk matriks 2x2.
3.  **Kunci Hill:** Agar Hill Cipher dapat didekripsi, determinan matriks kunci **harus** memiliki invers modular terhadap 26. Matriks default `[[6, 23], [11, 4]]` adalah matriks yang valid.
""")
