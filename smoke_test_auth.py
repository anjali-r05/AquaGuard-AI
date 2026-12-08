"""Live smoke test for local AquaGuard auth API. Run while Flask is running."""
import json
import urllib.error
import urllib.request
import uuid

BASE = 'http://127.0.0.1:5000/api'

def request(path, method='GET', payload=None, token=None):
    data = None if payload is None else json.dumps(payload).encode('utf-8')
    headers = {'Content-Type': 'application/json'}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=8) as response:
            return response.status, json.loads(response.read().decode('utf-8'))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode('utf-8', errors='replace')
        try:
            body = json.loads(body)
        except json.JSONDecodeError:
            pass
        return exc.code, body


def main():
    status, health = request('/health')
    if status != 200 or not isinstance(health, dict) or not health.get('success'):
        raise SystemExit('FAIL: API health check failed. Start backend/app.py first.')

    email = f'aquaguard-smoke-{uuid.uuid4().hex[:12]}@example.test'
    password = f'AquaGuard-{uuid.uuid4().hex[:12]}9'
    status, created = request('/auth/register', 'POST', {
        'name': 'AquaGuard Smoke Test', 'email': email, 'password': password
    })
    if status != 201 or not isinstance(created, dict) or not created.get('token'):
        raise SystemExit(f'FAIL: Registration failed ({status}): {created}')

    status, logged_in = request('/auth/login', 'POST', {'email': email, 'password': password})
    if status != 200 or not isinstance(logged_in, dict) or not logged_in.get('token'):
        raise SystemExit(f'FAIL: Login failed ({status}): {logged_in}')

    status, current = request('/auth/me', token=logged_in['token'])
    if status != 200 or not isinstance(current, dict) or current.get('user', {}).get('email') != email:
        raise SystemExit(f'FAIL: Authenticated session check failed ({status}): {current}')

    status, wrong = request('/auth/login', 'POST', {'email': email, 'password': 'Wrong-password-123'})
    if status != 401:
        raise SystemExit(f'FAIL: Wrong password should be rejected with HTTP 401, got {status}.')

    print('PASS: API health check')
    print('PASS: New account registration')
    print('PASS: Login with correct password')
    print('PASS: Bearer session validation (/auth/me)')
    print('PASS: Incorrect password rejected')
    print('Authentication smoke test completed successfully.')


if __name__ == '__main__':
    main()
