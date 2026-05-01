import requests
import json
import time

BASE_URL = "http://localhost:5000"

def run_tests():
    print("=== TIC-TAC-TOE API TESTING ===")
    
    # 1. Register User 1
    print("\n[+] 1. P1 Ro'yxatdan o'tish")
    res = requests.post(f"{BASE_URL}/auth/signup", json={"login": "player1", "password": "password123"})
    print("Status:", res.status_code, res.json())
    
    # 2. Register User 2
    print("\n[+] 2. P2 Ro'yxatdan o'tish")
    res = requests.post(f"{BASE_URL}/auth/signup", json={"login": "player2", "password": "password123"})
    print("Status:", res.status_code, res.json())
    
    # 3. Login P1 va JWT olish
    print("\n[+] 3. P1 Login va Token olish")
    res = requests.post(f"{BASE_URL}/auth/login", json={"login": "player1", "password": "password123"})
    print("Status:", res.status_code)
    tokens_p1 = res.json()
    token_p1 = tokens_p1.get("access_token")
    print("P1 Access Token:", token_p1[:20] + "...")
    
    # 4. Login P2 va JWT olish
    print("\n[+] 4. P2 Login va Token olish")
    res = requests.post(f"{BASE_URL}/auth/login", json={"login": "player2", "password": "password123"})
    print("Status:", res.status_code)
    tokens_p2 = res.json()
    token_p2 = tokens_p2.get("access_token")
    
    # Headerlar
    headers_p1 = {"Authorization": f"Bearer {token_p1}"}
    headers_p2 = {"Authorization": f"Bearer {token_p2}"}
    
    # 5. P1 Game yaratish
    print("\n[+] 5. P1 o'yin yaratadi")
    res = requests.post(f"{BASE_URL}/games/create", headers=headers_p1)
    print("Status:", res.status_code, res.json())
    game_id = res.json().get("game_id")
    
    # 6. P2 Game ga qo'shiladi
    print("\n[+] 6. P2 o'yinga qo'shiladi")
    res = requests.post(f"{BASE_URL}/games/{game_id}/join", headers=headers_p2)
    print("Status:", res.status_code, res.json())
    
    # 7. O'yin harakatlarini qilib X yutish ssenariysi
    moves = [
        (headers_p1, 1), # X (P1)
        (headers_p2, 4), # O (P2)
        (headers_p1, 2), # X (P1)
        (headers_p2, 5), # O (P2)
        (headers_p1, 3)  # X (P1) - Yutadi
    ]
    
    print("\n[+] 7. O'yin harakatlari...")
    for h, m in moves:
        res = requests.post(f"{BASE_URL}/games/{game_id}/move", headers=h, json={"position": m})
        print(f"Move {m} - Status:", res.status_code, res.json())
        
    # 8. P1 History ni ko'rish
    print("\n[+] 8. P1 O'yin tarixi")
    res = requests.get(f"{BASE_URL}/games/history", headers=headers_p1)
    print("Status:", res.status_code, json.dumps(res.json(), indent=2))
    
    # 9. Leaderboard
    print("\n[+] 9. Leaderboard")
    res = requests.get(f"{BASE_URL}/users/leaderboard")
    print("Status:", res.status_code, json.dumps(res.json(), indent=2))
    
    # 10. Refresh token
    print("\n[+] 10. Refresh token")
    res = requests.post(f"{BASE_URL}/auth/refresh", json={"refresh_token": tokens_p1.get("refresh_token")})
    print("Status:", res.status_code)
    print("New Access Token:", res.json().get("access_token")[:20] + "...")

if __name__ == "__main__":
    run_tests()
