from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
from app.database import get_db
from app.models import Admin
from app.schemas import AdminLogin, TokenResponse, AdminResponse
import os

router = APIRouter()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

# Use a fixed secret key for development
SECRET_KEY = "your-super-secret-key-for-development-please-change-in-production-2024"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 480

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    # Convert sub to string if it's not already
    if 'sub' in to_encode and not isinstance(to_encode['sub'], str):
        to_encode['sub'] = str(to_encode['sub'])
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def get_current_admin(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
    token = credentials.credentials
    print(f"Validating token: {token[:50]}...")
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        admin_id_str = payload.get("sub")
        print(f"Token payload: {payload}")
        
        if admin_id_str is None:
            print("No sub in token")
            raise HTTPException(status_code=401, detail="Invalid token")
        
        # Convert string to int
        admin_id = int(admin_id_str)
        print(f"Admin ID from token: {admin_id}")
        
    except JWTError as e:
        print(f"JWT Error: {e}")
        raise HTTPException(status_code=401, detail=f"Invalid token: {str(e)}")
    except ValueError as e:
        print(f"Value conversion error: {e}")
        raise HTTPException(status_code=401, detail="Invalid token format")
    
    admin = db.query(Admin).filter(Admin.id == admin_id).first()
    if admin is None:
        print(f"Admin not found with id: {admin_id}")
        raise HTTPException(status_code=401, detail="Admin not found")
    
    print(f"Token valid for admin: {admin.username}")
    return admin

@router.post("/login", response_model=TokenResponse)
def login(admin_login: AdminLogin, db: Session = Depends(get_db)):
    print(f"Login attempt for username: {admin_login.username}")
    
    admin = db.query(Admin).filter(Admin.username == admin_login.username).first()
    
    if not admin or not verify_password(admin_login.password, admin.password_hash):
        print("Invalid credentials")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password"
        )
    
    admin.last_login = datetime.utcnow()
    db.commit()
    
    # Create token with admin id as string
    access_token = create_access_token(data={"sub": admin.id})
    print(f"Token created for admin {admin.username} with sub={admin.id}")
    
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        admin=AdminResponse(
            id=admin.id,
            username=admin.username,
            email=admin.email,
            full_name=admin.full_name,
            role=admin.role
        )
    )
