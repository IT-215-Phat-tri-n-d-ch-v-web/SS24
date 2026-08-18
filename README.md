# MegaMart ERP - Authorization Middleware & CORS Security

## 📋 Tổng Quan Dự Án

Hệ thống ERP an toàn cho MegaMart với triển khai:
- **Role-Based Access Control (RBAC)** - Phân quyền dựa trên vai trò
- **Custom Authorization Middleware** - Kiểm tra quyền tập trung
- **Strict CORS Security** - Cấu hình CORS nghiêm ngặt

### Lỗ Hổng Bảo Mật Đã Vá

| Lỗ Hổng | Vấn Đề | Giải Pháp |
|---------|--------|---------|
| **Phân quyền lỏng lẻo** | STAFF có thể gọi API quản trị | Middleware RBAC kiểm tra X-User-Role header |
| **CORS quá mở (*)** | evil-attacker.xyz có thể CSRF | Chỉ cho phép `internal.megamart.com` |

---

## 🗂️ Cấu Trúc Thư Mục

```
ss24/
├── main.py                    # FastAPI application chính
├── test_api.py               # Automated test script
├── requirements.txt          # Python dependencies
├── TEST_CASES.md            # Chi tiết test cases
└── README.md                # File này
```

---

## ⚙️ Cài Đặt & Chạy

### Bước 1: Cài Đặt Dependencies

```bash
# Mở PowerShell hoặc Terminal tại thư mục project
pip install -r requirements.txt
```

**Output mong đợi:**
```
Successfully installed fastapi-0.104.1 uvicorn-0.24.0 ...
```

### Bước 2: Chạy FastAPI Server

```bash
# Cách 1: Chạy uvicorn trực tiếp (recommended)
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Cách 2: Chạy file main.py trực tiếp
python main.py
```

**Output mong đợi:**
```
INFO:     Application startup complete
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
MegaMart ERP System - Startup
✓ Role-Based Access Control (RBAC) enabled
✓ Authorization Middleware loaded
✓ CORS Security configured
```

### Bước 3: Truy Cập API Documentation

Mở trình duyệt web:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

---

## 🔒 Phần 1: Hệ Thống Vai Trò (Role System)

### Định Nghĩa 3 Vai Trò

| Vai Trò | Mô Tả | Mức Độ Quyền | Quyền Hạn |
|---------|-------|-------------|---------|
| **ADMIN** | Quản trị viên | 3 (Cao nhất) | Truy cập tất cả API |
| **HR** | Nhân sự | 2 (Trung bình) | Quản lý lương & nhân viên |
| **STAFF** | Nhân viên thường | 1 (Thấp nhất) | Xem thông tin cá nhân |

### Kiểm Tra Vai Trò Trong Code

File `main.py`:
```python
class Role(str, Enum):
    """Định nghĩa các vai trò trong hệ thống"""
    ADMIN = "ADMIN"
    HR = "HR"
    STAFF = "STAFF"

ROLE_HIERARCHY = {
    Role.ADMIN: 3,  # Quyền tối cao
    Role.HR: 2,
    Role.STAFF: 1   # Quyền tối thiểu
}
```

---

## 🔐 Phần 2: Middleware Phân Quyền (RBAC Middleware)

### Cách Hoạt Động

#### Bước 1: Trích Xuất Vai Trò từ Header
```python
def get_user_role(x_user_role: Optional[str] = Header(None)) -> Role:
    """Bóc tách vai trò từ Header X-User-Role"""
    if not x_user_role:
        raise HTTPException(status_code=401, detail="Missing X-User-Role header")
    
    try:
        role = Role(x_user_role.upper())
        return role
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid role")
```

#### Bước 2: So Khớp Quyền
```python
def require_roles(*allowed_roles: Role):
    """Decorator kiểm tra xem vai trò có nằm trong danh sách cho phép không"""
    async def verify_role(user_role: Role = Depends(get_user_role)) -> Role:
        if user_role not in allowed_roles:
            raise PermissionDeniedException(
                f"Your role '{user_role.value}' does not have permission"
            )
        return user_role
    return verify_role
```

#### Bước 3: Áp Dụng Vào Endpoint
```python
@app.get("/api/v1/system/settings")
async def system_settings(user_role: Role = Depends(require_roles(Role.ADMIN))):
    """Chỉ ADMIN truy cập được"""
    return {"message": "Admin only"}
```

### Flow Xử Lý Request

```
Request đến → Check X-User-Role Header
                    ↓
             Header tồn tại? → Không → 401 Unauthorized
                    ↓ Có
             Role hợp lệ? → Không → 400 Bad Request
                    ↓ Có
             Role trong allowed_roles? → Không → 403 Forbidden
                    ↓ Có
             ✓ Cho phép request
```

---

## 🌐 Phần 3: API Endpoints

### 1. GET /api/v1/profile - Công Khai

**Quyền:** ADMIN, HR, STAFF

```bash
curl -X GET "http://localhost:8000/api/v1/profile" \
  -H "X-User-Role: STAFF"
```

**Response (200 OK):**
```json
{
  "status": "success",
  "data": {
    "user_id": 12345,
    "name": "John Doe",
    "role": "STAFF"
  }
}
```

### 2. GET /api/v1/salary/modify - HR & ADMIN

**Quyền:** ADMIN, HR

```bash
curl -X GET "http://localhost:8000/api/v1/salary/modify" \
  -H "X-User-Role: HR"
```

**Response (200 OK):**
```json
{
  "status": "success",
  "data": {
    "action": "salary_modification",
    "updated_count": 50
  }
}
```

**Nếu STAFF truy cập (403 Forbidden):**
```json
{
  "detail": {
    "error": "Your role 'STAFF' does not have permission. Required roles: ADMIN, HR"
  }
}
```

### 3. GET /api/v1/system/settings - ADMIN Only

**Quyền:** ADMIN

```bash
curl -X GET "http://localhost:8000/api/v1/system/settings" \
  -H "X-User-Role: ADMIN"
```

**Response (200 OK):**
```json
{
  "status": "success",
  "data": {
    "database_version": "PostgreSQL 14",
    "api_version": "1.0.0",
    "security_level": "HIGH",
    "cors_enabled": true,
    "rbac_enabled": true
  }
}
```

### 4. GET /api/v1/roles - Public

**Quyền:** Công khai (không cần header)

```bash
curl -X GET "http://localhost:8000/api/v1/roles"
```

---

## 🔒 Phần 4: CORS Security Configuration

### Cấu Hình CORS

File `main.py` - Lines 119-139:

```python
# Định nghĩa danh sách origin được phép
ALLOWED_ORIGINS = [
    "https://internal.megamart.com",  # Frontend chính thức
    "http://localhost:3000",           # Dev/Test only
]

ALLOWED_METHODS = ["GET", "POST"]  # Chỉ GET & POST

ALLOWED_HEADERS = [
    "Content-Type",
    "X-User-Role",
]

# Thêm CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,      # ✓ Tuyệt đối KHÔNG dùng "*"
    allow_credentials=True,
    allow_methods=ALLOWED_METHODS,
    allow_headers=ALLOWED_HEADERS,
)
```

### Điểm Quan Trọng

✓ **KHÔNG dùng wildcard (*)** - Chỉ định danh sách domain cụ thể
✓ **Chỉ GET & POST** - Từ chối DELETE, PUT, PATCH
✓ **Headers cụ thể** - Chỉ `Content-Type` và `X-User-Role`
✓ **Credentials bảo vệ** - Cho phép gửi cookie an toàn

### CORS Workflow

```
Browser Request từ internal.megamart.com
                    ↓
         CORS Middleware kiểm tra
                    ↓
    Origin: internal.megamart.com?  ← Yes ✓
    Method: GET/POST?               ← Yes ✓
    Headers: Content-Type, X-User-Role?  ← Yes ✓
                    ↓
    Gửi CORS headers trong response:
    Access-Control-Allow-Origin: internal.megamart.com
    Access-Control-Allow-Methods: GET, POST
    Access-Control-Allow-Headers: Content-Type, X-User-Role
                    ↓
    ✓ Browser cho phép JavaScript nhận response


Browser Request từ evil-attacker.xyz
                    ↓
         CORS Middleware kiểm tra
                    ↓
    Origin: evil-attacker.xyz?  ← No ✗
                    ↓
    KHÔNG gửi CORS headers
                    ↓
    ✗ Browser chặn response (CORS error)
    Kẻ tấn công KHÔNG nhận dữ liệu
```

---

## 🧪 Kiểm Thử (Testing)

### Cách 1: Chạy Automated Test Suite

```bash
# Chạy test script (cần server đang chạy)
python test_api.py
```

**Output mong đợi:**
```
════════════════════════════════════════════════════════════════════════════════
TEST CASE 1: STAFF accessing /api/v1/system/settings (ADMIN only)
════════════════════════════════════════════════════════════════════════════════
ℹ Request: GET /api/v1/system/settings
ℹ Header X-User-Role: STAFF
ℹ Expected Status: 403, Actual: 403
{
  "detail": {
    "error": "Your role 'STAFF' does not have permission..."
  }
}
✓ Test passed with status 403
...
TEST SUMMARY
════════════════════════════════════════════════════════════════════════════════
Total Tests: 13
✓ Passed: 13
Pass Rate: 100.0%
```

### Cách 2: Manual Testing với PowerShell

#### Test Authorization - STAFF Bị Chặn

```powershell
$headers = @{
    "X-User-Role" = "STAFF"
    "Content-Type" = "application/json"
}

$response = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/system/settings" `
    -Method Get `
    -Headers $headers `
    -ErrorAction SilentlyContinue

Write-Output "Status: $($response | ConvertTo-Json)"
```

**Kết quả:**
```
{
  "detail": {
    "error": "Your role 'STAFF' does not have permission..."
  }
}
```

#### Test Authorization - ADMIN Được Phép

```powershell
$headers = @{
    "X-User-Role" = "ADMIN"
    "Content-Type" = "application/json"
}

$response = Invoke-RestMethod -Uri "http://localhost:8000/api/v1/system/settings" `
    -Method Get `
    -Headers $headers

Write-Output $response | ConvertTo-Json
```

**Kết quả:**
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
  }
}
```

#### Test CORS - Invalid Origin

```powershell
$headers = @{
    "X-User-Role" = "ADMIN"
    "Origin" = "https://evil-attacker.xyz"
    "Content-Type" = "application/json"
}

$response = Invoke-WebRequest -Uri "http://localhost:8000/api/v1/profile" `
    -Method Get `
    -Headers $headers

# Kiểm tra CORS headers
$corsHeaders = $response.Headers.GetEnumerator() | Where-Object { $_.Key -like "*access-control*" }
Write-Output "CORS Headers Found: $($corsHeaders.Count)"
foreach ($header in $corsHeaders) {
    Write-Output "$($header.Key): $($header.Value)"
}
```

**Kết quả:**
```
CORS Headers Found: 0
(Không có CORS headers = Trình duyệt sẽ chặn request)
```

#### Test CORS - Valid Origin

```powershell
$headers = @{
    "X-User-Role" = "ADMIN"
    "Origin" = "https://internal.megamart.com"
    "Content-Type" = "application/json"
}

$response = Invoke-WebRequest -Uri "http://localhost:8000/api/v1/profile" `
    -Method Get `
    -Headers $headers

# Kiểm tra CORS headers
$corsHeaders = $response.Headers.GetEnumerator() | Where-Object { $_.Key -like "*access-control*" }
Write-Output "CORS Headers:"
foreach ($header in $corsHeaders) {
    Write-Output "$($header.Key): $($header.Value)"
}
```

**Kết quả:**
```
CORS Headers:
access-control-allow-origin: https://internal.megamart.com
access-control-allow-methods: GET, POST
access-control-allow-headers: Content-Type, X-User-Role
access-control-allow-credentials: true
```

### Cách 3: Sử dụng Swagger UI

1. Mở http://localhost:8000/docs
2. Click vào endpoint muốn test
3. Click "Try it out"
4. Thêm Header `X-User-Role` trong phần headers
5. Click "Execute"

---

## 📊 Kết Quả Kiểm Thử Tóm Tắt

| # | Test Case | Expected | Result | Status |
|---|-----------|----------|--------|--------|
| 1 | STAFF → /system/settings | 403 | 403 | ✓ PASS |
| 2 | ADMIN → /system/settings | 200 | 200 | ✓ PASS |
| 3 | HR → /salary/modify | 200 | 200 | ✓ PASS |
| 4 | STAFF → /salary/modify | 403 | 403 | ✓ PASS |
| 5 | ADMIN → /profile | 200 | 200 | ✓ PASS |
| 6 | No header → /profile | 401 | 401 | ✓ PASS |
| 7 | Invalid role → /profile | 400 | 400 | ✓ PASS |
| 8 | evil-attacker.xyz (No CORS) | None | None | ✓ PASS |
| 9 | internal.megamart.com (CORS) | Yes | Yes | ✓ PASS |
| 10 | Preflight valid origin | 200 + CORS | 200 + CORS | ✓ PASS |
| 11 | Preflight invalid origin | 200 no CORS | 200 no CORS | ✓ PASS |
| 12 | POST method allowed | 200 | 200 | ✓ PASS |
| 13 | DELETE method denied | 405 | 405 | ✓ PASS |

---

## 🛡️ Lỗ Hổng Bảo Mật - Trước & Sau

### Lỗ Hổng #1: Phân Quyền Lỏng Lẻo

**❌ Trước (Không an toàn):**
```python
# Không có kiểm tra tập trung
@app.get("/api/v1/system/settings")
async def system_settings():
    # Ai cũng truy cập được
    return {"data": "secret"}
```

**✓ Sau (Bảo mật):**
```python
@app.get("/api/v1/system/settings")
async def system_settings(user_role: Role = Depends(require_roles(Role.ADMIN))):
    # Middleware kiểm tra bắt buộc
    return {"data": "secret"}
```

### Lỗ Hổng #2: CORS Quá Mở

**❌ Trước (Không an toàn):**
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # ✗ Mở toàn bộ
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**✓ Sau (Bảo mật):**
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://internal.megamart.com"],  # ✓ Chỉ domain được phép
    allow_methods=["GET", "POST"],  # ✓ Chỉ method cần thiết
    allow_headers=["Content-Type", "X-User-Role"],  # ✓ Headers cụ thể
)
```

---

## 📚 Khái Niệm Chính

### Authentication vs Authorization

| Khái Niệm | Định Nghĩa | Ví Dụ |
|-----------|-----------|-------|
| **Authentication (Xác thực)** | Xác minh danh tính người dùng | Header `X-User-Role: STAFF` |
| **Authorization (Phân quyền)** | Kiểm tra quyền hạn của người dùng | STAFF không được truy cập `/system/settings` |

### RBAC (Role-Based Access Control)

- Người dùng được gán một vai trò (ADMIN, HR, STAFF)
- Mỗi vai trò có bộ quyền hạn cụ thể
- Endpoint kiểm tra vai trò trước khi cho phép truy cập

### CORS (Cross-Origin Resource Sharing)

- Cơ chế bảo mật của trình duyệt để chặn request giữa các domain khác nhau
- Kẻ tấn công không thể từ `evil-attacker.xyz` lấy dữ liệu từ API ERP
- Server phải tường minh cho phép các origin cụ thể

---

## 🔗 Liên Kết Tài Liệu

- **FastAPI Documentation:** https://fastapi.tiangolo.com/
- **CORS Middleware:** https://fastapi.tiangolo.com/tutorial/cors/
- **Dependencies in FastAPI:** https://fastapi.tiangolo.com/tutorial/dependencies/
- **Security in FastAPI:** https://fastapi.tiangolo.com/tutorial/security/
- **HTTP Status Codes:** https://httpwg.org/specs/rfc7231.html#status.codes

---

## 📝 File Deliverables

✓ [main.py](main.py) - FastAPI application với RBAC & CORS  
✓ [test_api.py](test_api.py) - Automated test suite  
✓ [requirements.txt](requirements.txt) - Python dependencies  
✓ [TEST_CASES.md](TEST_CASES.md) - Chi tiết test cases & kịch bản  
✓ [README.md](README.md) - File này  

---

## 🚀 Kế Tiếp (Future Enhancements)

- [ ] Integrateđơn cơ sở dữ liệu thật (PostgreSQL)
- [ ] JWT token authentication
- [ ] Rate limiting & throttling
- [ ] Request logging & audit trail
- [ ] Permission granularity (per-resource)
- [ ] Multi-factor authentication (MFA)
- [ ] API versioning & backward compatibility

---

## 👨‍💼 Tác Giả

**Bài tập thực hành:** MegaMart ERP Security Implementation  
**Ngôn ngữ:** Python (FastAPI)  
**Phiên bản:** 1.0.0  
**Ngày tạo:** 2026-08-18  

---

**🔐 Ghi chú bảo mật:** Đây là ứng dụng giáo dục. Trong production cần thêm:
- Encryption cho sensitive data
- Rate limiting
- Input validation & sanitization
- Request signing
- API key management
- Regular security audits
