# Authentication Security Test Report

## 1. Password Storage

- Database field: `password_hash`
- Hashing function: Werkzeug `generate_password_hash()`
- Verification function: Werkzeug `check_password_hash()`
- Database inspection: Four user records had 162-character password hashes.
- Result: Password hashing implementation verified.

## 2. Incorrect Password Test — Development

- Environment: Flask development server
- URL: `http://127.0.0.1:5000/login`
- Method: POST
- Test: Existing email with an incorrect password.
- Expected result: Authentication rejected.
- Actual HTTP status: 401 UNAUTHORIZED
- Response: `{"error":"wrong email or password"}`
- Result: PASS

## 3. Docker Health Check

- Environment: Docker
- URL: `http://127.0.0.1:5001/health`
- Method: GET
- Actual HTTP status: 200 OK
- Response: `{"status":"ok"}`
- Result: PASS

## 4. Incorrect Password Test — Docker

- Environment: Docker
- URL: `http://127.0.0.1:5001/login`
- Method: POST
- Test: Existing email with an incorrect password.
- Expected result: Authentication rejected.
- Actual HTTP status: 401 UNAUTHORIZED
- Response: `{"error":"wrong email or password"}`
- Result: PASS

## 5. Docker User Registration

- Environment: Docker
- URL: `http://127.0.0.1:5001/auth/register`
- Method: POST
- Test account: `docker-security-test@example.com`
- Actual HTTP status: 201 CREATED
- Returned user ID: 2
- Result: PASS

## 6. Successful JWT Login — Docker

- Environment: Docker
- URL: `http://127.0.0.1:5001/login`
- Method: POST
- Test: Login using the newly registered account and correct password.
- Actual HTTP status: 200 OK
- Result: PASS
- Evidence: API returned a signed JWT.

## 7. Authenticated User Endpoint — Docker

- Environment: Docker
- URL: `http://127.0.0.1:5001/me`
- Method: GET
- Authentication: Valid JWT in the Bearer authorization header.
- Actual HTTP status: 200 OK
- Response identified:
  - Email: `docker-security-test@example.com`
  - User ID: `2`
- Result: PASS

## 8. Invalid Token Rejection — Docker

- Environment: Docker
- URL: `http://127.0.0.1:5001/listings`
- Method: POST
- Test: Request using an invalid placeholder token.
- Actual HTTP status: 401 UNAUTHORIZED
- Response: `{"error":"invalid or expired token"}`
- Result: PASS

## 9. Role-Based Authorization — Docker

- Environment: Docker
- URL: `http://127.0.0.1:5001/listings`
- Method: POST
- Test: Authenticated ordinary user attempted to create an administrator-only listing.
- User role: `user`
- Actual HTTP status: 403 FORBIDDEN
- Response: `{"error":"not allowed"}`
- Result: PASS

## 10. Database Integrity After Authorization Denial

- Environment: Docker PostgreSQL
- Database: `foodassistance`
- Table: `listing`
- Verification: `SELECT COUNT(*) FROM listing;`
- Actual result: 0 records
- Result: PASS
- Conclusion: The denied request did not create a listing.

## 11. Authentication and Authorization Conclusions

The application uses password hashing rather than storing plaintext passwords.

Incorrect credentials are rejected with HTTP 401 in both the Flask development environment and Docker environment.

The Docker API successfully registered a user, authenticated the user's password, issued a JWT, and accepted that JWT for access to a protected endpoint.

Invalid tokens are rejected with HTTP 401.

Authenticated ordinary users are denied access to administrator-only functionality with HTTP 403.

The PostgreSQL database verification confirmed that the denied listing request did not modify the listing table.

## 12. Testing Notes

Development and Docker are separate application environments. Their test results are documented separately.

JWT values and passwords are intentionally excluded from this report.

Successful JWT login issuance, protected endpoint access, invalid token rejection, role-based authorization, and database integrity were verified in Docker.
