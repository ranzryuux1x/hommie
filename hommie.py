# ── kimi_bulk_generator.py ──────────────────────────
import requests
import json
import time
import random
import string
from concurrent.futures import ThreadPoolExecutor, as_completed

class KimiAccountGenerator:
    def __init__(self, threads=5, delay_range=(1, 3)):
        self.session = requests.Session()
        self.threads = threads
        self.delay_range = delay_range
        self.base_url = "https://kimi.moonshot.cn"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Content-Type': 'application/json',
            'Accept': 'application/json, text/plain, */*',
            'Origin': self.base_url,
            'Referer': f'{self.base_url}/',
        }
        self.results = []
        
    def generate_random_credentials(self):
        """Generate random email and password for account creation"""
        timestamp = int(time.time())
        random_str = ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))
        email = f"user{timestamp}{random_str}@tempmail.com"
        password = ''.join(random.choices(string.ascii_letters + string.digits + "!@#$%", k=12))
        username = f"user_{random_str}"
        return {
            'email': email,
            'password': password,
            'username': username
        }
    
    def solve_captcha(self):
        """Placeholder for captcha solving - would integrate with captcha service"""
        # In production, integrate with 2Captcha, Anti-Captcha, or similar
        return "mock_captcha_token"
    
    def create_account(self, credentials):
        """Create a single Kimi AI account"""
        try:
            # Step 1: Get registration page to collect cookies/tokens
            self.session.get(f'{self.base_url}/register', headers=self.headers)
            
            # Step 2: Prepare registration payload
            captcha_token = self.solve_captcha()
            
            payload = {
                'email': credentials['email'],
                'password': credentials['password'],
                'username': credentials['username'],
                'captcha_token': captcha_token,
                'invite_code': ''
            }
            
            # Step 3: Send registration request
            response = self.session.post(
                f'{self.base_url}/api/auth/register',
                json=payload,
                headers=self.headers
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    return {
                        'status': 'success',
                        'email': credentials['email'],
                        'password': credentials['password'],
                        'username': credentials['username'],
                        'token': data.get('token', ''),
                        'user_id': data.get('user_id', '')
                    }
                else:
                    return {
                        'status': 'failed',
                        'email': credentials['email'],
                        'error': data.get('message', 'Unknown error')
                    }
            else:
                return {
                    'status': 'failed',
                    'email': credentials['email'],
                    'error': f'HTTP {response.status_code}: {response.text}'
                }
                
        except Exception as e:
            return {
                'status': 'error',
                'email': credentials['email'],
                'error': str(e)
            }
    
    def generate_batch(self, count=10):
        """Generate multiple accounts using thread pool"""
        print(f"[+] Starting bulk generation of {count} accounts...")
        
        credentials_list = [self.generate_random_credentials() for _ in range(count)]
        successful = 0
        failed = 0
        
        with ThreadPoolExecutor(max_workers=self.threads) as executor:
            future_to_cred = {}
            
            for creds in credentials_list:
                future = executor.submit(self.create_account, creds)
                future_to_cred[future] = creds
            
            for future in as_completed(future_to_cred):
                result = future.result()
                self.results.append(result)
                
                if result['status'] == 'success':
                    successful += 1
                    print(f"[✓] Created: {result['email']}")
                else:
                    failed += 1
                    print(f"[✗] Failed: {result['email']} - {result.get('error', 'Unknown')}")
                
                # Random delay between requests
                delay = random.uniform(*self.delay_range)
                time.sleep(delay)
        
        print(f"\n[+] Generation complete: {successful} successful, {failed} failed")
        return self.results
    
    def save_results(self, filename='kimi_accounts.json'):
        """Save results to JSON file"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)
        print(f"[+] Results saved to {filename}")
    
    def save_csv(self, filename='kimi_accounts.csv'):
        """Save successful accounts to CSV"""
        import csv
        successful = [r for r in self.results if r['status'] == 'success']
        
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['email', 'password', 'username', 'token', 'user_id'])
            writer.writeheader()
            for account in successful:
                writer.writerow({
                    'email': account['email'],
                    'password': account['password'],
                    'username': account['username'],
                    'token': account.get('token', ''),
                    'user_id': account.get('user_id', '')
                })
        print(f"[+] CSV saved to {filename}")


def main():
    generator = KimiAccountGenerator(threads=5, delay_range=(1, 3))
    
    # Generate 20 accounts
    results = generator.generate_batch(count=20)
    
    # Save results
    generator.save_results()
    generator.save_csv()
    
    # Print summary
    successful = [r for r in results if r['status'] == 'success']
    print(f"\n{'='*50}")
    print(f"SUMMARY")
    print(f"{'='*50}")
    print(f"Total attempted: {len(results)}")
    print(f"Successful: {len(successful)}")
    print(f"Failed: {len(results) - len(successful)}")


if __name__ == '__main__':
    main()
