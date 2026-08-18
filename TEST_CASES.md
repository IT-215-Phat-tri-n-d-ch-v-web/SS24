# Test Cases - MegaMart ERP Authorization & CORS Security

## Mục Lục
1. [Hướng dẫn cài đặt và chạy](#hướng-dẫn-cài-đặt)
2. [Test Authorization/RBAC](#test-authorization)
3. [Test CORS Security](#test-cors)
4. [Test Cases Chi Tiết](#test-cases-chi-tiết)

---

## Hướng dẫn Cài đặt

### 1. Cài đặt Dependencies

```bash
# Mở terminal/PowerShell tại thư mục project
pip install -r requirements.txt
```

### 2. Chạy FastAPI Server

```bash
# Cách 1: Dùng uvicorn trực tiếp
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Cách 2: Chạy từ file main.py
python main.py
```

**Kết quả mong đợi:**
```
INFO:     Application startup complete
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

### 3. Truy cập API Documentation

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

---

## Test Authorization/RBAC

### Test Case 1: STAFF Role Truy cập GET /api/v1/system/settings (Chỉ ADMIN)

**Mô tả:** Kiểm tra hệ thống chặn nhân viên thường (STAFF) truy cập API quản trị hệ thống

**Cách test:**

#### Using cURL:
```bash
curl -X GET "http://localhost:8000/api/v1/system/settings" \
  -H "X-User-Role: STAFF" \
  -H "Content-Type: application/json"
```

#### Using PowerShell:
```powershell
$headers = @{
    "X-User-Role" = "STAFF"
    "Content-Type" = "application/json"
}

Invoke-RestMethod -Uri "http://localhost:8000/api/v1/system/settings" `
    -Method Get `
    -Headers $headers
```

#### Using Python requests:
```python
import requests

headers = {
    "X-User-Role": "STAFF",
    "Content-Type": "application/json"
}

response = requests.get(
    "http://localhost:8000/api/v1/system/settings",
    headers=headers
)

print(f"Status Code: {response.status_code}")
print(f"Response: {response.json()}")
```

**Kết quả mong đợi:**
```json
{
  "detail": {
    "error": "Your role 'STAFF' does not have permission. Required roles: ADMIN"
  }
}
```

**HTTP Status Code:** `403 Forbidden`

**Giải thích:** ✓ Middleware đã chặn thành công request không hợp lệ

---

### Test Case 2: ADMIN Role Truy cập GET /api/v1/system/settings (Chỉ ADMIN)

**Mô tả:** Kiểm tra hệ thống cho phép ADMIN truy cập API quản trị hệ thống

**Cách test:**

#### Using cURL:
```bash
curl -X GET "http://localhost:8000/api/v1/system/settings" \
  -H "X-User-Role: ADMIN" \
  -H "Content-Type: application/json"
```

#### Using PowerShell:
```powershell
$headers = @{
    "X-User-Role" = "ADMIN"
    "Content-Type" = "application/json"
}

Invoke-RestMethod -Uri "http://localhost:8000/api/v1/system/settings" `
    -Method Get `
    -Headers $headers
```

**Kết quả mong đợi:**
```json
{
  "status": "success",
  "data": {
    "database_version": "PostgreSQL 14",
    "api_version": "1.0.0",
    "security_level": "HIGH",
    "cors_enabled": true,
    "rbac_enabled": true,
    "system_health": "OPTIMAL"
  },
  "message": "System settings endpoint - Admin only access",
  "accessed_by_role": "ADMIN"
}
```

**HTTP Status Code:** `200 OK`

**Giải thích:** ✓ Middleware cho phép ADMIN truy cập thành công

---

### Test Case 3: HR Role Truy cập GET /api/v1/salary/modify (ADMIN + HR)

**Mô tả:** Kiểm tra hệ thống cho phép HR thay đổi lương

**Cách test:**

#### Using cURL:
```bash
curl -X GET "http://localhost:8000/api/v1/salary/modify" \
  -H "X-User-Role: HR" \
  -H "Content-Type: application/json"
```

#### Using PowerShell:
```powershell
$headers = @{
    "X-User-Role" = "HR"
    "Content-Type" = "application/json"
}

Invoke-RestMethod -Uri "http://localhost:8000/api/v1/salary/modify" `
    -Method Get `
    -Headers $headers
```

**Kết quả mong đợi:**
```json
{
  "status": "success",
  "data": {
    "action": "salary_modification",
    "updated_count": 50,
    "timestamp": "2026-08-18T10:30:00Z"
  },
  "message": "Salary modification endpoint - Access granted",
  "accessed_by_role": "HR"
}
```

**HTTP Status Code:** `200 OK`

**Giải thích:** ✓ HR role được phép truy cập API thay đổi lương

---

### Test Case 4: STAFF Truy cập GET /api/v1/salary/modify (Chỉ ADMIN + HR)

**Mô tả:** Kiểm tra hệ thống chặn STAFF không thể thay đổi lương

**Cách test:**

#### Using cURL:
```bash
curl -X GET "http://localhost:8000/api/v1/salary/modify" \
  -H "X-User-Role: STAFF" \
  -H "Content-Type: application/json"
```

**Kết quả mong đợi:**
```json
{
  "detail": {
    "error": "Your role 'STAFF' does not have permission. Required roles: ADMIN, HR"
  }
}
```

**HTTP Status Code:** `403 Forbidden`

**Giải thích:** ✓ STAFF bị chặn không thể sửa lương

---

### Test Case 5: Tất cả Roles Truy cập GET /api/v1/profile (Công khai)

**Mô tả:** Kiểm tra tất cả các vai trò đều có quyền xem thông tin cá nhân

#### Test với ADMIN:
```bash
curl -X GET "http://localhost:8000/api/v1/profile" \
  -H "X-User-Role: ADMIN" \
  -H "Content-Type: application/json"
```

#### Test với HR:
```bash
curl -X GET "http://localhost:8000/api/v1/profile" \
  -H "X-User-Role: HR" \
  -H "Content-Type: application/json"
```

#### Test với STAFF:
```bash
curl -X GET "http://localhost:8000/api/v1/profile" \
  -H "X-User-Role: STAFF" \
  -H "Content-Type: application/json"
```

**Kết quả mong đợi (tất cả):**
```json
{
  "status": "success",
  "data": {
    "user_id": 12345,
    "name": "John Doe",
    "email": "john@megamart.com",
    "role": "ADMIN",  // hoặc HR, hoặc STAFF
    "department": "Engineering"
  },
  "message": "Personal profile retrieved successfully"
}
```

**HTTP Status Code:** `200 OK`

**Giải thích:** ✓ Tất cả vai trò đều có quyền xem profile

---

### Test Case 6: Request Không Có Header X-User-Role

**Mô tả:** Kiểm tra hệ thống yêu cầu header phân quyền

**Cách test:**

```bash
curl -X GET "http://localhost:8000/api/v1/profile" \
  -H "Content-Type: application/json"
```

**Kết quả mong đợi:**
```json
{
  "detail": {
    "error": "Missing X-User-Role header"
  }
}
```

**HTTP Status Code:** `401 Unauthorized`

**Giải thích:** ✓ Hệ thống bắt buộc phải có header X-User-Role

---

### Test Case 7: Invalid Role

**Mô tả:** Kiểm tra hệ thống từ chối vai trò không hợp lệ

**Cách test:**

```bash
curl -X GET "http://localhost:8000/api/v1/profile" \
  -H "X-User-Role: INVALID_ROLE" \
  -H "Content-Type: application/json"
```

**Kết quả mong đợi:**
```json
{
  "detail": {
    "error": "Invalid role: INVALID_ROLE. Valid roles: ['ADMIN', 'HR', 'STAFF']"
  }
}
```

**HTTP Status Code:** `400 Bad Request`

**Giải thích:** ✓ Hệ thống kiểm tra tính hợp lệ của vai trò

---

## Test CORS Security

### Test Case 8: CORS - Request từ Origin Không Hợp Lệ

**Mô tả:** Kiểm tra hệ thống từ chối request từ domain không được phép

**Cách test (Sử dụng Python):**

```python
import requests

# Gửi request với Origin không được phép
headers = {
    "X-User-Role": "ADMIN",
    "Origin": "https://evil-attacker.xyz",
    "Content-Type": "application/json"
}

response = requests.get(
    "http://localhost:8000/api/v1/profile",
    headers=headers
)

print(f"Status Code: {response.status_code}")
print(f"Response Headers:")
for key, value in response.headers.items():
    print(f"  {key}: {value}")

# Kiểm tra xem có header CORS không
cors_headers = [k for k in response.headers.keys() if 'access-control' in k.lower()]
print(f"\nCORS Headers found: {cors_headers if cors_headers else 'NONE'}")

if 'access-control-allow-origin' not in [k.lower() for k in response.headers.keys()]:
    print("✓ Test PASSED: No CORS headers for invalid origin")
else:
    print("✗ Test FAILED: CORS headers were sent for invalid origin")
```

**Kết quả mong đợi:**
- **Không có** header `Access-Control-Allow-Origin` trong response
- Origin không được liệt kê trong `allowed_origins`
- Trình duyệt sẽ chặn response này

**Giải thích:** ✓ CORS Middleware từ chối request từ domain không được phép

---

### Test Case 9: CORS - Request từ Origin Hợp Lệ

**Mô tả:** Kiểm tra hệ thống cho phép request từ domain được phép

**Cách test:**

```python
import requests

# Gửi request từ origin được phép
headers = {
    "X-User-Role": "ADMIN",
    "Origin": "https://internal.megamart.com",
    "Content-Type": "application/json"
}

response = requests.get(
    "http://localhost:8000/api/v1/profile",
    headers=headers
)

print(f"Status Code: {response.status_code}")
print(f"CORS Headers:")
for key, value in response.headers.items():
    if 'access-control' in key.lower():
        print(f"  {key}: {value}")

# Kiểm tra headers CORS quan trọng
print("\n✓ CORS Validation:")
print(f"  Access-Control-Allow-Origin: {response.headers.get('access-control-allow-origin', 'NOT FOUND')}")
print(f"  Access-Control-Allow-Methods: {response.headers.get('access-control-allow-methods', 'NOT FOUND')}")
print(f"  Access-Control-Allow-Headers: {response.headers.get('access-control-allow-headers', 'NOT FOUND')}")
```

**Kết quả mong đợi:**
```
Status Code: 200

✓ CORS Validation:
  Access-Control-Allow-Origin: https://internal.megamart.com
  Access-Control-Allow-Methods: GET, POST
  Access-Control-Allow-Headers: Content-Type, X-User-Role
```

**Giải thích:** ✓ CORS Headers được gửi cho origin được phép

---

### Test Case 10: CORS - Preflight Request (OPTIONS)

**Mô tả:** Kiểm tra handshake CORS preflight từ origin hợp lệ

**Cách test:**

```bash
curl -X OPTIONS "http://localhost:8000/api/v1/salary/modify" \
  -H "Origin: https://internal.megamart.com" \
  -H "Access-Control-Request-Method: GET" \
  -H "Access-Control-Request-Headers: X-User-Role" \
  -v
```

**Kết quả mong đợi (từ kết quả của -v):**
```
< HTTP/1.1 200 OK
< access-control-allow-origin: https://internal.megamart.com
< access-control-allow-methods: GET, POST
< access-control-allow-headers: Content-Type, X-User-Role
< access-control-allow-credentials: true
```

**Giải thích:** ✓ Server trả lời preflight request thành công

---

### Test Case 11: CORS - Preflight Từ Invalid Origin

**Mô tả:** Kiểm tra từ chối CORS preflight từ origin không được phép

**Cách test:**

```bash
curl -X OPTIONS "http://localhost:8000/api/v1/salary/modify" \
  -H "Origin: https://evil-attacker.xyz" \
  -H "Access-Control-Request-Method: GET" \
  -H "Access-Control-Request-Headers: X-User-Role" \
  -v
```

**Kết quả mong đợi:**
- Status code: 200 (Server vẫn trả lời)
- **NHƯNG** **KHÔNG** có header `Access-Control-Allow-Origin` trong response
- Trình duyệt sẽ đọc response này và **từ chối** gửi request thực tế

**Giải thích:** ✓ Trình duyệt sẽ chặn request do không nhận được CORS headers

---

### Test Case 12: CORS - Chỉ Cho Phép GET & POST

**Mô tả:** Kiểm tra hệ thống chỉ cho phép GET và POST, từ chối DELETE/PUT

**Cách test DELETE (không được phép):**

```bash
curl -X DELETE "http://localhost:8000/api/v1/profile" \
  -H "Origin: https://internal.megamart.com" \
  -H "X-User-Role: ADMIN" \
  -v
```

**Kết quả mong đợi:**
- Status: 405 Method Not Allowed
- **Không có** header `Access-Control-Allow-Origin`

**Cách test OPTIONS with PUT:**

```bash
curl -X OPTIONS "http://localhost:8000/api/v1/profile" \
  -H "Origin: https://internal.megamart.com" \
  -H "Access-Control-Request-Method: PUT" \
  -v
```

**Kết quả mong đợi:**
- CORS headers sẽ **không** cho phép PUT
- Trình duyệt sẽ từ chối request

**Giải thích:** ✓ Chỉ GET và POST được cho phép

---

### Test Case 13: CORS - Chỉ Cho Phép Headers Cụ Thể

**Mô tả:** Kiểm tra hệ thống từ chối header không được phép

**Cách test:**

```bash
curl -X OPTIONS "http://localhost:8000/api/v1/profile" \
  -H "Origin: https://internal.megamart.com" \
  -H "Access-Control-Request-Method: GET" \
  -H "Access-Control-Request-Headers: X-User-Role, Authorization, X-Custom-Header" \
  -v
```

**Kết quả mong đợi:**
```
< access-control-allow-headers: Content-Type, X-User-Role
```

- Chỉ `Content-Type` và `X-User-Role` được liệt kê
- `Authorization` và `X-Custom-Header` **KHÔNG** được phép
- Trình duyệt sẽ từ chối request nếu nó chứa `X-Custom-Header`

**Giải thích:** ✓ Chỉ headers được phép được chấp nhận

---

## Test Cases Chi Tiết - Tóm Tắt

| Test Case | Endpoint | Role | Method | Expected Status | Expected Behavior |
|-----------|----------|------|--------|-----------------|-------------------|
| 1 | `/api/v1/system/settings` | STAFF | GET | 403 | Permission Denied |
| 2 | `/api/v1/system/settings` | ADMIN | GET | 200 | Success |
| 3 | `/api/v1/salary/modify` | HR | GET | 200 | Success |
| 4 | `/api/v1/salary/modify` | STAFF | GET | 403 | Permission Denied |
| 5 | `/api/v1/profile` | ADMIN/HR/STAFF | GET | 200 | Success |
| 6 | `/api/v1/profile` | (no header) | GET | 401 | Missing Header |
| 7 | `/api/v1/profile` | INVALID_ROLE | GET | 400 | Invalid Role |
| 8 | Any | ADMIN | GET | - | No CORS headers (evil-attacker.xyz) |
| 9 | Any | ADMIN | GET | 200 | CORS headers sent (internal.megamart.com) |
| 10 | Any | ADMIN | OPTIONS | 200 | Preflight OK (valid origin) |
| 11 | Any | ADMIN | OPTIONS | 200 | No CORS headers (invalid origin) |
| 12 | Any | ADMIN | DELETE/PUT | - | Method not allowed / No CORS |
| 13 | Any | ADMIN | GET | - | Only allowed headers sent |

---

## Kết Luận Kiểm Thử

✓ **Authorization Middleware Hoạt Động Chính Xác:**
- Role-Based Access Control (RBAC) được triển khai thành công
- Các endpoint được bảo vệ theo vai trò
- Middleware kiểm tra X-User-Role header bắt buộc
- Trả về 403 Forbidden cho quyền không đủ

✓ **CORS Security Được Tái Cấu Hình Nghiêm Ngặt:**
- Loại bỏ `allow_origins=["*"]` (wildcard)
- Chỉ cho phép `https://internal.megamart.com`
- Chỉ cho phép GET và POST methods
- Chỉ cho phép `Content-Type` và `X-User-Role` headers
- Request từ origin không được phép bị chặn hoàn toàn

✓ **Lỗ Hổng Bảo Mật Đã Được Vá:**
1. ✓ Lỗ hổng #1 (Phân quyền): Middleware RBAC chặn truy cập trái phép
2. ✓ Lỗ hổng #2 (CORS): Origin evil-attacker.xyz bị từ chối hoàn toàn
