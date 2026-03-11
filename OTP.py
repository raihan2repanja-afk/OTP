import requests
import time
import sys
import os

# ==========================================
# KONFIGURASI API (SESUAI REQUEST USER)
# ==========================================
API_KEY = "9bA52c6A"
# API Key 2Captcha (Simpan untuk referensi)
# TWO_CAPTCHA_API_KEY = "7225eb1132354f33dddf37b9f819bfda"

BASE_URL = "https://hero-sms.com/stubs/handler_api.php"

# Daftar Layanan Populer
SERVICES = {
    "wa": "WhatsApp",
    "tg": "Telegram",
    "go": "Google/Gmail",
    "fb": "Facebook",
    "lf": "TikTok",
    "blz": "MiniPay (Celo)",
    "ni": "Gojek",
    "jg": "Grab",
    "fr": "Dana",
    "xh": "OVO",
    "ka": "Shopee"
}

# Daftar Negara Populer
COUNTRIES = {
    "6": "Indonesia",
    "10": "Vietnam",
    "4": "Filipina",
    "52": "Thailand",
    "7": "Malaysia",
    "22": "India",
    "12": "USA"
}

class HeroSMS:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = BASE_URL

    def _request(self, action, params=None):
        if params is None:
            params = {}
        params["api_key"] = self.api_key
        params["action"] = action
        
        try:
            # Menggunakan timeout 30 detik untuk menghindari hang
            response = requests.get(self.base_url, params=params, timeout=30)
            return response.text
        except Exception as e:
            return f"ERROR_CONNECTION: {str(e)}"

    def get_balance(self):
        res = self._request("getBalance")
        if "ACCESS_BALANCE" in res:
            return res.split(":")[1]
        return res

    def get_number(self, service, country):
        params = {"service": service, "country": country}
        res = self._request("getNumber", params)
        return res

    def get_status(self, activation_id):
        params = {"id": activation_id}
        res = self._request("getStatus", params)
        return res

    def set_status(self, activation_id, status):
        # 1: Siap (Biasanya otomatis)
        # 3: Request OTP Ulang
        # 6: Selesai / Sukses
        # 8: Batalkan / Cancel
        params = {"id": activation_id, "status": status}
        res = self._request("setStatus", params)
        return res

def main():
    api = HeroSMS(API_KEY)
    
    os.system('cls' if os.name == 'nt' else 'clear')
    print("=" * 50)
    print("         HERO-SMS WHATSAPP OTP TOOL          ")
    print("=" * 50)
    
    # Check Balance
    balance = api.get_balance()
    print(f"[*] Saldo Akun: {balance}")
    
    if "ERROR" in balance or "BAD" in balance:
        print("[!] Gagal mengambil saldo. Cek API KEY di skrip.")
        return

    # Hardcode Service to WhatsApp
    service = "wa"
    print(f"[*] Layanan: {SERVICES[service]}")

    # Choose Country
    print("\n[ PILIH NEGARA ]")
    country_list = list(COUNTRIES.keys())
    for i, code in enumerate(country_list):
        print(f" {i+1}. {COUNTRIES[code]} (ID: {code})")
    
    choice_c = input("\nPilih nomor (default 1 untuk Indonesia): ").strip()
    if choice_c.isdigit() and 1 <= int(choice_c) <= len(country_list):
        country = country_list[int(choice_c)-1]
    else:
        country = "6"

    print("-" * 50)
    print(f"[*] Memesan nomor WhatsApp - {COUNTRIES[country]}...")
    
    while True:
        res = api.get_number(service, country)
        
        if "ACCESS_NUMBER" in res:
            parts = res.split(":")
            act_id = parts[1]
            phone = parts[2]
            
            print(f"[+] NOMOR WHATSAPP DIDAPAT!")
            print(f"    ID Aktivasi : {act_id}")
            print(f"    Nomor HP    : {phone}")
            print(f"    (Silakan salin nomor tersebut ke WhatsApp)")
            
            print("\n[*] Menunggu SMS OTP (Gunakan Ctrl+C untuk STOP)...")
            start_time = time.time()
            timeout = 1200 # 20 Menit untuk WA agar lebih leluasa
            
            try:
                while time.time() - start_time < timeout:
                    status = api.get_status(act_id)
                    
                    if "STATUS_OK" in status:
                        otp_code = status.split(":")[1]
                        print(f"\n\n[!!!] KODE OTP WA: {otp_code}")
                        print("-" * 50)
                        
                        # Tandai selesai
                        api.set_status(act_id, 6)
                        print("[*] Status ditandai SELESAI di Hero-SMS.")
                        return
                    
                    elif "STATUS_WAIT_CODE" in status:
                        elapsed = int(time.time() - start_time)
                        m, s = divmod(elapsed, 60)
                        sys.stdout.write(f"\r    Menunggu SMS... [{m:02d}:{s:02d}]   ")
                        sys.stdout.flush()
                    
                    elif "STATUS_CANCEL" in status:
                        print("\n[!] Pesanan dibatalkan atau kadaluarsa.")
                        return
                    
                    else:
                        sys.stdout.write(f"\r    Status: {status}      ")
                        sys.stdout.flush()
                    
                    time.sleep(5)
                
                print("\n\n[!] Waktu habis (Timeout).")
                pilih = input("Batalkan nomor ini? (y/n): ").lower()
                if pilih == 'y':
                    api.set_status(act_id, 8)
                    print("[*] Pesanan dibatalkan.")
                    return
            
            except KeyboardInterrupt:
                print("\n\n[*] Dihentikan oleh user.")
                pilih = input("Batalkan nomor ini (Refund) atau biarkan? (y/n): ").lower()
                if pilih == 'y':
                    api.set_status(act_id, 8)
                    print("[*] Pesanan dibatalkan.")
                else:
                    print("[*] Keluar dari monitoring.")
                return

        elif "NO_NUMBERS" in res:
            # Tetap mencoba tanpa mencetak pesan error berulang kali
            sys.stdout.write("\r[!] Stok kosong. Mencoba lagi... (Harap tunggu)   ")
            sys.stdout.flush()
            time.sleep(3) # Jeda 3 detik setiap percobaan
        elif "NO_BALANCE" in res:
            print(f"\n[!] Gagal: Saldo tidak cukup! Sisa: {balance}")
            return
        else:
            # Error lainnya (misal API Down), kita coba lagi juga
            sys.stdout.write(f"\r[!] Respon Server: {res}. Mencoba lagi...   ")
            sys.stdout.flush()
            time.sleep(5)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n[!] TERJADI ERROR: {e}")
    input("\nTekan Enter untuk menutup...")
