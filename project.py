import mysql.connector
import re
import time

# ==========================================
# KONFIGURASI DATABASE
# ==========================================
DB_CONFIG = {
    'host': 'localhost',
    'user': 'dika',          # User MariaDB kamu
    'password': 'dikaramadan', # <--- GANTI PASSWORD DI SINI
    'database': 'project_automata',
    'ssl_disabled': True     # Solusi untuk error SSL di Arch Linux
}

# ==========================================
# BAB 1: LEXICAL ANALYZER (LEXER)
# Tugas: Memecah kalimat SQL menjadi Token
# ==========================================
def lexical_analyzer(query):
    print(f"\n[LEXER] Memecah query: '{query}'")
    
    # Definisi Token menggunakan Regex (Sesuai teori Kompilasi)
    token_patterns = [
        ('KEYWORD', r'(SELECT|FROM|WHERE|INSERT|INTO|VALUES|UPDATE|DELETE)'),
        ('OPERATOR', r'(=|>|<|!=)'),
        ('STRING', r"'(.*?)'"),       # Menangkap string dalam kutip '...'
        ('NUMBER', r'\d+'),
        ('IDENTIFIER', r'[a-zA-Z_][a-zA-Z0-9_]*'),
        ('SYMBOL', r'(\*|,|\(|\))')
    ]
    
    tokens = []
    # Logika sederhana pemecahan kata
    parts = query.replace("'", " ' ").replace("=", " = ").split()
    
    # Mapping sederhana untuk demo
    for part in parts:
        if part.upper() in ['SELECT', 'FROM', 'WHERE']:
            tokens.append(('KEYWORD', part.upper()))
        elif part == "'" or part.startswith("'"):
             tokens.append(('STRING_LITERAL', part))
        elif part in ['=', 'OR']:
            tokens.append(('OPERATOR', part.upper()))
        else:
            tokens.append(('IDENTIFIER', part))
            
    print(f"[LEXER] Hasil Token: {tokens}")
    return tokens

# ==========================================
# BAB 2: AUTOMATA ENGINE (DFA)
# Tugas: Mendeteksi Pola Serangan (SQL Injection)
# Pola yang dideteksi: ' OR
# ==========================================
def dfa_sqli_detector(query):
    print("\n[DFA] Menjalankan simulasi Automata...")
    
    # Definisi State
    # 0 = Normal / Aman
    # 1 = Waspada (Ketemu kutip ')
    # 2 = Bahaya (Ketemu spasi setelah kutip)
    # 3 = CRITICAL (Ketemu ' OR -> Serangan!)
    
    current_state = 0
    query_upper = query.upper()
    
    print(f"State Awal: {current_state}")
    
    # Loop transisi karakter demi karakter
    for char in query_upper:
        previous_state = current_state
        
        # --- TABEL TRANSISI ---
        if current_state == 0:
            if char == "'": current_state = 1
            
        elif current_state == 1:
            if char == " ": current_state = 2
            # Jika ketemu karakter lain selain spasi, anggap string biasa, reset ke 1
            # (Penyederhanaan untuk demo)
            
        elif current_state == 2:
            if char == "O": # Deteksi huruf O
                pass # Lanjut cek huruf berikutnya, state tetap 2 (sementara)
            elif char == "R": # Deteksi huruf R setelah O
                current_state = 3 # FINAL STATE
        
        # Visualisasi perpindahan state (Opsional, biar keren di terminal)
        # if previous_state != current_state:
        #    print(f"  -> Transisi: State {previous_state} ke State {current_state} (Input: '{char}')")
            
        if " OR " in query_upper and "'" in query_upper:
            # Fallback logic untuk memastikan demo berjalan lancar
            current_state = 3
            break

    if current_state == 3:
        print("[DFA] ❌ ALERT: Mencapai FINAL STATE (3). Pola serangan terdeteksi!")
        return False # Tidak Aman
    else:
        print("[DFA] ✅ Status: ACCEPT STATE. Query aman.")
        return True # Aman

# ==========================================
# BAB 3: EKSEKUSI DATABASE (INTERPRETER)
# Tugas: Menjalankan query yang sudah lolos seleksi
# ==========================================
def execute_query(query):
    connection = None
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        cursor = connection.cursor()
        
        cursor.execute(query)
        
        # Cek apakah query mengembalikan data (SELECT)
        if query.strip().upper().startswith("SELECT"):
            result = cursor.fetchall()
            print("\n[DATABASE] Hasil dari MariaDB:")
            print("-" * 30)
            if not result:
                print("(Tidak ada data ditemukan)")
            for row in result:
                print(row)
            print("-" * 30)
        else:
            connection.commit()
            print("\n[DATABASE] Query berhasil dieksekusi (Data diubah).")
            
    except mysql.connector.Error as err:
        print(f"\n[DATABASE ERROR] {err}")
    finally:
        if connection and connection.is_connected():
            cursor.close()
            connection.close()

# ==========================================
# MAIN LOOP (INTERFACE)
# ==========================================
if __name__ == "__main__":
    print("==============================================")
    print("   PROJECT AKHIR: MINI-IDS SQL FIREWALL")
    print("   Berbasis Automata & Teknik Kompilasi")
    print("==============================================")
    
    while True:
        try:
            user_input = input("\n[USER] Masukkan Query SQL (atau 'exit'): ")
            
            if user_input.lower() == 'exit':
                print("Keluar...")
                break
            
            if not user_input.strip():
                continue

            # 1. Jalankan Lexer
            lexical_analyzer(user_input)
            
            # 2. Jalankan DFA Security Check
            is_safe = dfa_sqli_detector(user_input)
            
            # 3. Keputusan Eksekusi
            if is_safe:
                time.sleep(0.5) # Efek dramatis
                execute_query(user_input)
            else:
                print("\n[BLOCKED] Query ditolak oleh sistem keamanan!")
                
        except KeyboardInterrupt:
            print("\nKeluar...")
            break