# Authentication Security Test Report

## 1. Password Storage

- Database field: password_hash
- Hashing function: Werkzeug generate_password_hash()
- Verification function: Werkzeug check_password_hash()
- Database inspection: Four user records had 162-character password hashes.
- Result: Password hashing implementation verified.

## 2. Incorrect Password Test — Development

- Environment: Flask development server
- URL: http://127.0.0.1:5000/login
- Method: POST
- Test: Existing email with an incorrect password.
- Expected result: Authentication rejected.
- Actual HTTP status: 401 UNAUTHORIZED
- Response: {"error":"wrong email or password"}
- Result: PASS

## 3. Docker Health Check

- Environment: Docker
- URL: http://127.0.0.1:5001/health
- Method: GET
- Actual HTTP status: 200 OK
- Response: {"status":"ok"}
- Result: PASS

## 4. Incorrect Password Test — Docker

- Environment: Docker
- URL: http://127.0.0.1:5001/login
- Method: POST
- Test: Existing email with an incorrect password.
- Expected result: Authentication rejected.
- Actual HTTP status: 401 UNAUTHORIZED
- Response: {"error":"wrong email or password"}
- Result: PASS

## 5. Authentication Conclusions

The application uses password hashing rather than storing
plaintext passwords.

Incorrect credentials are rejected with HTTP 401 in both
the Flask development environment and Docker environment.

The Docker health endpoint also returned HTTP 200,
confirming that the containerized API was responding.

## 6. Testing Notes

Development and Docker are separate application environments.
Their test results are documented separately.

Successful JWT login issuance should be verified separately.
