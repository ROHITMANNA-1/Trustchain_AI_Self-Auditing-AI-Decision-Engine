import re
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.models.auth import User, Organization, OrganizationMember
from app.schemas.auth import RegisterRequest, LoginRequest, TokenResponse, UserOut
from app.security.auth import (
    VALID_ROLES,
    hash_password,
    verify_password,
    create_access_token,
    get_current_user,
    get_user_org_membership,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])
users_router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email.lower()).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    role = payload.role.upper() if payload.role.upper() in VALID_ROLES else "ANALYST"
    user = User(
        email=payload.email.lower(),
        full_name=payload.full_name.strip(),
        hashed_password=hash_password(payload.password),
        role=role,
    )
    db.add(user)
    db.flush()

    base_slug = re.sub(r"[^a-z0-9]+", "-", payload.organization_name.lower()).strip("-") or "org"
    slug = f"{base_slug}-{user.id[:8]}"
    org = Organization(name=payload.organization_name.strip(), slug=slug)
    db.add(org)
    db.flush()

    membership = OrganizationMember(organization_id=org.id, user_id=user.id, role=role)
    db.add(membership)
    db.commit()
    db.refresh(user)

    token = create_access_token({"sub": user.id, "role": user.role, "org_id": org.id})
    return TokenResponse(
        access_token=token,
        user=UserOut(
            id=user.id,
            email=user.email,
            full_name=user.full_name,
            role=user.role,
            organization_id=org.id,
            organization_name=org.name,
        ),
    )


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")

    membership = get_user_org_membership(db, user)
    org = db.query(Organization).filter(Organization.id == membership.organization_id).first()
    token = create_access_token({"sub": user.id, "role": user.role, "org_id": membership.organization_id})
    return TokenResponse(
        access_token=token,
        user=UserOut(
            id=user.id,
            email=user.email,
            full_name=user.full_name,
            role=user.role,
            organization_id=membership.organization_id,
            organization_name=org.name if org else None,
        ),
    )


@router.post("/logout")
def logout(current_user: User = Depends(get_current_user)):
    return {"message": "Logged out successfully", "user_id": current_user.id}


@users_router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    membership = get_user_org_membership(db, current_user)
    org = db.query(Organization).filter(Organization.id == membership.organization_id).first()
    return UserOut(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        role=current_user.role,
        organization_id=membership.organization_id,
        organization_name=org.name if org else None,
    )
