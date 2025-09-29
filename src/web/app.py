import logging
from typing import List, Optional

from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
from sqlalchemy.orm import Session

from ..database import db_manager
from ..container import container
from ..controllers import UserController, TaskController, AdminController
from ..models import User, Address, CreditCard
from ..web.schemas import (
    UserResponse,
    AddressResponse,
    CreditCardResponse,
    StatsResponse,
    TaskResponse,
    DeleteResponse,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="User Data Management System",
    description="Web interface for viewing user data fetched from external APIs",
    version="2.0.0",
)

templates = Jinja2Templates(directory="src/web/templates")


def get_db_session() -> Session:
    session = db_manager.SessionLocal()
    try:
        yield session
    finally:
        session.close()


def get_user_controller() -> UserController:
    return UserController(
        container.user_service,
        container.address_service,
        container.credit_card_service,
    )


def get_task_controller() -> TaskController:
    return TaskController(
        container.user_service,
        container.address_service,
        container.credit_card_service,
        container.api_client,
    )


def get_admin_controller() -> AdminController:
    return AdminController(
        container.user_service,
        container.address_service,
        container.credit_card_service,
    )


def _get_statistics(db: Session) -> dict:
    user_controller = get_user_controller()
    return user_controller.get_statistics(db)


@app.get("/", response_class=HTMLResponse)
async def dashboard(
    request: Request,
    db: Session = Depends(get_db_session),
    user_controller: UserController = Depends(get_user_controller),
):
    try:
        stats = user_controller.get_statistics(db)
        recent_users = user_controller.get_recent_users(db)

        return templates.TemplateResponse(
            "dashboard.html",
            {
                "request": request,
                "stats": stats,
                "recent_users": recent_users,
                "title": "Dashboard",
            },
        )
    except Exception as e:
        logger.error(f"Dashboard error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/api/stats", response_model=StatsResponse)
async def get_stats(
    db: Session = Depends(get_db_session),
    user_controller: UserController = Depends(get_user_controller),
):
    try:
        stats = user_controller.get_statistics(db)
        return StatsResponse(**stats)
    except Exception as e:
        logger.error(f"Stats API error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch statistics")


@app.get("/api/users", response_model=List[UserResponse])
async def get_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db_session),
    user_controller: UserController = Depends(get_user_controller),
):
    return user_controller.get_users(db, skip, limit)


@app.get("/api/users/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    db: Session = Depends(get_db_session),
    user_controller: UserController = Depends(get_user_controller),
):
    return user_controller.get_user_by_id(db, user_id)


@app.get("/api/addresses", response_model=List[AddressResponse])
async def get_addresses(
    user_id: Optional[int] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db_session),
):
    try:
        query = db.query(Address)
        if user_id:
            query = query.filter(Address.user_id == user_id)

        addresses = query.offset(skip).limit(limit).all()
        return [AddressResponse.from_orm(addr) for addr in addresses]
    except Exception as e:
        logger.error(f"Addresses API error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch addresses")


@app.get("/api/credit-cards", response_model=List[CreditCardResponse])
async def get_credit_cards(
    user_id: Optional[int] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db_session),
):
    try:
        query = db.query(CreditCard)
        if user_id:
            query = query.filter(CreditCard.user_id == user_id)

        credit_cards = query.offset(skip).limit(limit).all()
        return [CreditCardResponse.from_orm(card) for card in credit_cards]
    except Exception as e:
        logger.error(f"Credit cards API error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch credit cards")


@app.get("/users", response_class=HTMLResponse)
async def users_page(
    request: Request,
    page: int = Query(1, ge=1),
    db: Session = Depends(get_db_session),
    user_controller: UserController = Depends(get_user_controller),
):
    try:
        skip = (page - 1) * 20
        users = user_controller.get_users(db, skip, 20)
        stats = user_controller.get_statistics(db)

        total_users = stats["total_users"]
        total_pages = (total_users + 19) // 20

        return templates.TemplateResponse(
            "users.html",
            {
                "request": request,
                "users": users,
                "stats": stats,
                "current_page": page,
                "total_pages": total_pages,
                "title": "Users",
            },
        )
    except Exception as e:
        logger.error(f"Users page error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/users/{user_id}", response_class=HTMLResponse)
async def user_detail_page(
    request: Request,
    user_id: int,
    db: Session = Depends(get_db_session),
    user_controller: UserController = Depends(get_user_controller),
):
    try:
        user = user_controller.get_user_by_id(db, user_id)
        return templates.TemplateResponse(
            "user_detail.html",
            {"request": request, "user": user, "title": f"User: {user.name}"},
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"User detail page error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/admin", response_class=HTMLResponse)
async def admin_page(request: Request):
    return templates.TemplateResponse(
        "admin.html", {"request": request, "title": "Administration"}
    )


@app.get("/api-docs", include_in_schema=False)
async def api_docs_redirect():
    return RedirectResponse(url="/docs")


@app.post("/api/tasks/fetch-users", response_model=TaskResponse)
async def trigger_fetch_users(
    task_controller: TaskController = Depends(get_task_controller),
):
    return task_controller.trigger_fetch_users()


@app.post("/api/tasks/fetch-addresses", response_model=TaskResponse)
async def trigger_fetch_addresses(
    task_controller: TaskController = Depends(get_task_controller),
):
    return task_controller.trigger_fetch_addresses()


@app.post("/api/tasks/fetch-credit-cards", response_model=TaskResponse)
async def trigger_fetch_credit_cards(
    task_controller: TaskController = Depends(get_task_controller),
):
    return task_controller.trigger_fetch_credit_cards()


@app.post("/api/tasks/fetch-all", response_model=TaskResponse)
async def trigger_fetch_all(
    task_controller: TaskController = Depends(get_task_controller),
):
    return task_controller.trigger_fetch_all()


@app.post("/api/tasks/delete-all", response_model=DeleteResponse)
async def delete_all_data(
    admin_controller: AdminController = Depends(get_admin_controller),
):
    return admin_controller.delete_all_data()


@app.delete("/api/users", response_model=DeleteResponse)
async def delete_all_users(
    admin_controller: AdminController = Depends(get_admin_controller),
):
    return admin_controller.delete_all_data()


@app.delete("/api/users/{user_id}", response_model=DeleteResponse)
async def delete_user(
    user_id: int,
    admin_controller: AdminController = Depends(get_admin_controller),
):
    return admin_controller.delete_user_data(user_id)
