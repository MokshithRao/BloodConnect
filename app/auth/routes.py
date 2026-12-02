from fastapi import APIRouter, Depends, Form, HTTPException, Request, status
from sqlalchemy.orm import Session
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from datetime import date
from sqlalchemy.exc import IntegrityError

from app.database.dependency import get_db
from app.models.user import User
from app.models.user_session import UserSession
from app.models.donor_profile import DonorProfile
from app.models.recipient_profile import RecipientProfile
from app.auth.password import hash_password
from app.auth.session import generate_session_id, generate_csrf_token, get_session_expiry, validate_csrf_token


router = APIRouter(prefix="/auth", tags=["Authentication"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/register")
def register_page(request: Request, db: Session = Depends(get_db)):

    # Create a new anonymous session and CSRF token for the registration form.
    session_id = generate_session_id()
    csrf_token = generate_csrf_token()

    # Store the session details in the database.
    user_session = UserSession(
        id = session_id,
        csrf_token = csrf_token,
        expires_at = get_session_expiry()
    )

    db.add(user_session)
    db.commit()

    # Render the registration page and pass the CSRF token to the template.
    response = templates.TemplateResponse(
        request=request,
        name="register.html",
        context={"request": request, "csrf_token": csrf_token}
    )

     # Store the session ID in a secure browser cookie.
    response.set_cookie(
        key="session_id",
        value=session_id,
        httponly=True,
        samesite="lax",
        max_age=1800
    )

    return response



@router.post("/register")
def register_user(
    request: Request,
    csrf_token: str = Form(...),
    full_name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    password: str = Form(...),
    role: str = Form(...),
    city: str = Form(...),
    locality: str = Form(...),
    pin_code: str = Form(...),
    blood_group: str = Form(None),
    age: str = Form(""),
    last_donation_date: str = Form(""),
    db: Session = Depends(get_db)
):
    
    # Retrieve the anonymous session using the browser cookie.
    session_id = request.cookies.get("session_id")

    user_session = db.query(UserSession).filter(
        UserSession.id == session_id
    ).first()

    # Verify that the session exists and the CSRF token is valid.
    if not user_session or not validate_csrf_token(
        user_session.csrf_token, csrf_token
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid CSRF token."
        )


    # Allow only donor and recipient registration.
    if role not in ["donor", "recipient"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid registration role."
        )


    # Check whether the email is already registered.
    existing_user = db.query(User).filter(
        User.email == email
    ).first()


    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email is already registered."
        )


    # Validate additional details required for donor registration.
    if role == "donor":
        if not blood_group or not age:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Blood group and age are required for donors."
            )

        try:
            age = int(age)

            if last_donation_date:
                last_donation_date = date.fromisoformat(last_donation_date)
            else:
                last_donation_date = None

        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid age or last donation date."
            )

        
        # A donation date cannot be in the future.
        if last_donation_date and last_donation_date > date.today():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Last donation date cannot be in the future."
            )


        if age < 18:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Donors must at least 18 years old."
            )


        # Ensure the submitted blood group is valid.
        valid_blood_groups = [
            "A+", "A-", "B+", "B-",
            "AB+", "AB-", "O+", "O-"
        ]

        if blood_group not in valid_blood_groups:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid blood group."
            )

    try:
        # Create a new user account with a hashed password.
        new_user = User(
            full_name=full_name,
            email=email,
            phone=phone,
            password_hash=hash_password(password),
            role=role
        )

        db.add(new_user)
        db.flush()


        # Create a donor or recipient profile linked to the new user.
        if role == "donor":
            new_profile = DonorProfile(
                user_id=new_user.id,
                blood_group=blood_group,
                age=age,
                city=city,
                locality=locality,
                pin_code=pin_code,
                last_donation_date=last_donation_date
            )
        else:
            new_profile = RecipientProfile(
                user_id=new_user.id,
                city=city,
                locality=locality,
                pin_code=pin_code
            )

        db.add(new_profile)


        # Remove the temporary anonymous session after successful registration.
        db.delete(user_session)

        # Save the user account and profile together in one transaction.
        db.commit()

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Registration failed. Please try again."
        )

    # Redirect the user to the login page.
    response = RedirectResponse(
        url="/auth/login",
        status_code=status.HTTP_303_SEE_OTHER
    )

    # Remove the anonymous session cookie from the browser.
    response.delete_cookie("session_id")

    return response


