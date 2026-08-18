"""
ERP System - Authorization Middleware & CORS Security Implementation
FastAPI application with Role-Based Access Control (RBAC) and secure CORS configuration
"""

from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional, List
from enum import Enum
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ============================================================================
# PHẦN 1: ĐỊNH NGHĨA HỆ THỐNG VAI TRÒ (Role System Definition)
# ============================================================================

class Role(str, Enum):
    """Định nghĩa các vai trò trong hệ thống"""
    ADMIN = "ADMIN"
    HR = "HR"
    STAFF = "STAFF"


# Độ ưu tiên quyền hạn (Priority level)
ROLE_HIERARCHY = {
    Role.ADMIN: 3,  # Quyền tối cao
    Role.HR: 2,
    Role.STAFF: 1   # Quyền tối thiểu
}


# ============================================================================
# PHẦN 2: MIDDLEWARE PHÂN QUYỀN (Authorization Middleware & Dependency)
# ============================================================================

class PermissionDeniedException(HTTPException):
    """Custom exception for permission denied"""
    def __init__(self, detail: str = "Permission Denied"):
        super().__init__(status_code=403, detail={"error": detail})


def get_user_role(x_user_role: Optional[str] = Header(None)) -> Role:
    """
    Dependency để trích xuất vai trò người dùng từ Header X-User-Role
    
    Args:
        x_user_role: Header chứa thông tin vai trò người dùng
        
    Returns:
        Role: Vai trò của người dùng
        
    Raises:
        HTTPException: Nếu không cung cấp X-User-Role hoặc vai trò không hợp lệ
    """
    if not x_user_role:
        logger.warning("Request without X-User-Role header")
        raise HTTPException(
            status_code=401,
            detail={"error": "Missing X-User-Role header"}
        )
    
    try:
        role = Role(x_user_role.upper())
        logger.info(f"User role authenticated: {role}")
        return role
    except ValueError:
        logger.warning(f"Invalid role provided: {x_user_role}")
        raise HTTPException(
            status_code=400,
            detail={"error": f"Invalid role: {x_user_role}. Valid roles: {[r.value for r in Role]}"}
        )


def require_roles(*allowed_roles: Role):
    """
    Decorator/Dependency Factory để kiểm tra quyền truy cập dựa trên vai trò
    
    Args:
        allowed_roles: Danh sách các vai trò được phép truy cập API
        
    Returns:
        Dependency function
        
    Example:
        @app.get("/api/v1/admin-only")
        async def admin_only(role: Role = Depends(require_roles(Role.ADMIN))):
            return {"message": "Admin only access"}
    """
    async def verify_role(user_role: Role = Depends(get_user_role)) -> Role:
        """
        Hàm kiểm tra xem vai trò người dùng có nằm trong danh sách cho phép không
        """
        if user_role not in allowed_roles:
            logger.warning(
                f"Access denied for role {user_role}. "
                f"Allowed roles: {[r.value for r in allowed_roles]}"
            )
            raise PermissionDeniedException(
                f"Your role '{user_role.value}' does not have permission. "
                f"Required roles: {[r.value for r in allowed_roles]}"
            )
        
        logger.info(f"Access granted for role {user_role}")
        return user_role
    
    return verify_role


# ============================================================================
# PHẦN 3 & 4: KHỞI TẠO FASTAPI VỚI CORS VÀ ĐỊNH NGHĨA ENDPOINTS
# ============================================================================

# Khởi tạo FastAPI application
app = FastAPI(
    title="MegaMart ERP API",
    description="Secure ERP System with RBAC and CORS Protection",
    version="1.0.0"
)


# ============================================================================
# CORS MIDDLEWARE CONFIGURATION - Cấu hình CORS Nghiêm Ngặt
# ============================================================================
# Định nghĩa danh sách origin được phép
ALLOWED_ORIGINS = [
    "https://internal.megamart.com",  # Frontend chính thức của công ty
    "http://localhost:3000",           # Cho phép localhost để test/dev (có thể bỏ trong production)
]

ALLOWED_METHODS = ["GET", "POST"]  # Chỉ cho phép GET và POST

ALLOWED_HEADERS = [
    "Content-Type",
    "X-User-Role",  # Header tự định nghĩa cho phân quyền
]

ALLOW_CREDENTIALS = True  # Cho phép gửi cookie/credentials

# Thêm CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,      # Tuyệt đối KHÔNG dùng "*"
    allow_credentials=ALLOW_CREDENTIALS,
    allow_methods=ALLOWED_METHODS,
    allow_headers=ALLOWED_HEADERS,
)

logger.info("CORS Middleware configured with restricted origins")
logger.info(f"Allowed origins: {ALLOWED_ORIGINS}")
logger.info(f"Allowed methods: {ALLOWED_METHODS}")
logger.info(f"Allowed headers: {ALLOWED_HEADERS}")


# ============================================================================
# PHẦN 3: API ENDPOINTS THỬ NGHIỆM
# ============================================================================

@app.get("/")
async def root():
    """Health check endpoint - Không cần phân quyền"""
    return {
        "message": "MegaMart ERP API is running",
        "version": "1.0.0",
        "status": "healthy"
    }


@app.get("/api/v1/profile")
async def get_profile(user_role: Role = Depends(require_roles(Role.ADMIN, Role.HR, Role.STAFF))):
    """
    API: Xem thông tin cá nhân
    Quyền: Tất cả vai trò (ADMIN, HR, STAFF)
    """
    return {
        "status": "success",
        "data": {
            "user_id": 12345,
            "name": "John Doe",
            "email": "john@megamart.com",
            "role": user_role.value,
            "department": "Engineering"
        },
        "message": "Personal profile retrieved successfully"
    }


@app.get("/api/v1/salary/modify")
async def modify_salary(user_role: Role = Depends(require_roles(Role.ADMIN, Role.HR))):
    """
    API: Sửa bảng lương
    Quyền: Chỉ ADMIN và HR
    """
    return {
        "status": "success",
        "data": {
            "action": "salary_modification",
            "updated_count": 50,
            "timestamp": "2026-08-18T10:30:00Z"
        },
        "message": "Salary modification endpoint - Access granted",
        "accessed_by_role": user_role.value
    }


@app.get("/api/v1/system/settings")
async def system_settings(user_role: Role = Depends(require_roles(Role.ADMIN))):
    """
    API: Cấu hình hệ thống
    Quyền: Chỉ ADMIN
    """
    return {
        "status": "success",
        "data": {
            "database_version": "PostgreSQL 14",
            "api_version": "1.0.0",
            "security_level": "HIGH",
            "cors_enabled": True,
            "rbac_enabled": True,
            "system_health": "OPTIMAL"
        },
        "message": "System settings endpoint - Admin only access",
        "accessed_by_role": user_role.value
    }


# ============================================================================
# ADDITIONAL ENDPOINTS FOR TESTING
# ============================================================================

@app.get("/api/v1/roles")
async def get_available_roles():
    """
    API: Lấy danh sách các vai trò có sẵn
    Quyền: Công khai (không cần đăng nhập)
    """
    return {
        "available_roles": [
            {
                "name": "ADMIN",
                "description": "Administrator - Full system access",
                "level": 3
            },
            {
                "name": "HR",
                "description": "Human Resources - Manage employee info and payroll",
                "level": 2
            },
            {
                "name": "STAFF",
                "description": "Regular Staff - View personal info only",
                "level": 1
            }
        ]
    }


@app.post("/api/v1/log/access")
async def log_access(
    user_role: Role = Depends(get_user_role),
    action: Optional[str] = None
):
    """
    API: Ghi log truy cập
    Quyền: Tất cả role (chỉ cần header X-User-Role)
    """
    logger.info(f"Access log: Role={user_role.value}, Action={action}")
    return {
        "status": "logged",
        "role": user_role.value,
        "action": action,
        "timestamp": "2026-08-18T10:30:00Z"
    }


# ============================================================================
# EXCEPTION HANDLERS
# ============================================================================

@app.exception_handler(PermissionDeniedException)
async def permission_denied_handler(request, exc):
    """Handler cho các lỗi permission denied"""
    return JSONResponse(
        status_code=403,
        content=exc.detail
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handler cho các HTTP exceptions"""
    return JSONResponse(
        status_code=exc.status_code,
        content=exc.detail if isinstance(exc.detail, dict) else {"error": exc.detail}
    )


# ============================================================================
# STARTUP EVENT
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """Sự kiện khởi động ứng dụng"""
    logger.info("=" * 80)
    logger.info("MegaMart ERP System - Startup")
    logger.info("=" * 80)
    logger.info("✓ Role-Based Access Control (RBAC) enabled")
    logger.info("✓ Authorization Middleware loaded")
    logger.info("✓ CORS Security configured")
    logger.info("✓ Allowed origins: " + ", ".join(ALLOWED_ORIGINS))
    logger.info("=" * 80)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
