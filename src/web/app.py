import logging
from typing import List, Optional
from datetime import datetime

from fastapi import FastAPI, Depends, HTTPException, Query, BackgroundTasks
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.requests import Request
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import desc, func, delete

from ..database import db_manager
from ..models import User, Address, CreditCard
from .schemas import UserResponse, AddressResponse, CreditCardResponse, StatsResponse, TaskResponse, DeleteResponse
from ..tasks.user_tasks import fetch_and_store_users
from ..tasks.address_tasks import fetch_and_store_addresses_for_users
from ..tasks.credit_card_tasks import fetch_and_store_credit_cards_for_users

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="User Data Management System",
    description="Web interface for viewing user data fetched from external APIs",
    version="1.0.0"
)

templates = Jinja2Templates(directory="src/web/templates")


def get_db_session() -> Session:
    session = db_manager.SessionLocal()
    try:
        yield session
    finally:
        session.close()


@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request, db: Session = Depends(get_db_session)):
    try:
        stats = _get_statistics(db)
        recent_users = db.query(User).order_by(desc(User.created_at)).limit(5).all()

        return templates.TemplateResponse(
            "dashboard.html",
            {
                "request": request,
                "stats": stats,
                "recent_users": recent_users,
                "title": "Dashboard"
            }
        )
    except Exception as e:
        logger.error(f"Dashboard error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/api/stats", response_model=StatsResponse)
async def get_stats(db: Session = Depends(get_db_session)):
    try:
        stats = _get_statistics(db)
        return StatsResponse(**stats)
    except Exception as e:
        logger.error(f"Stats API error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch statistics")


@app.get("/api/users", response_model=List[UserResponse])
async def get_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db_session)
):
    try:
        users = db.query(User).options(
            joinedload(User.addresses),
            joinedload(User.credit_cards)
        ).offset(skip).limit(limit).all()

        return [UserResponse.from_orm(user) for user in users]
    except Exception as e:
        logger.error(f"Users API error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch users")


@app.get("/api/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, db: Session = Depends(get_db_session)):
    try:
        user = db.query(User).options(
            joinedload(User.addresses),
            joinedload(User.credit_cards)
        ).filter(User.id == user_id).first()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        return UserResponse.from_orm(user)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"User API error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch user")


@app.get("/api/addresses", response_model=List[AddressResponse])
async def get_addresses(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    user_id: Optional[int] = Query(None),
    db: Session = Depends(get_db_session)
):
    try:
        query = db.query(Address)

        if user_id:
            query = query.filter(Address.user_id == user_id)

        addresses = query.offset(skip).limit(limit).all()
        return [AddressResponse.from_orm(address) for address in addresses]
    except Exception as e:
        logger.error(f"Addresses API error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch addresses")


@app.get("/api/credit-cards", response_model=List[CreditCardResponse])
async def get_credit_cards(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    user_id: Optional[int] = Query(None),
    db: Session = Depends(get_db_session)
):
    try:
        query = db.query(CreditCard)

        if user_id:
            query = query.filter(CreditCard.user_id == user_id)

        cards = query.offset(skip).limit(limit).all()
        return [CreditCardResponse.from_orm(card) for card in cards]
    except Exception as e:
        logger.error(f"Credit cards API error: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to fetch credit cards")


@app.get("/users", response_class=HTMLResponse)
async def users_page(
    request: Request,
    page: int = Query(1, ge=1),
    db: Session = Depends(get_db_session)
):
    try:
        page_size = 20
        skip = (page - 1) * page_size

        users = db.query(User).offset(skip).limit(page_size).all()
        total_users = db.query(User).count()
        total_pages = (total_users + page_size - 1) // page_size

        return templates.TemplateResponse(
            "users.html",
            {
                "request": request,
                "users": users,
                "current_page": page,
                "total_pages": total_pages,
                "total_users": total_users,
                "title": "Users"
            }
        )
    except Exception as e:
        logger.error(f"Users page error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/users/{user_id}", response_class=HTMLResponse)
async def user_detail_page(
    request: Request,
    user_id: int,
    db: Session = Depends(get_db_session)
):
    try:
        user = db.query(User).options(
            joinedload(User.addresses),
            joinedload(User.credit_cards)
        ).filter(User.id == user_id).first()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        return templates.TemplateResponse(
            "user_detail.html",
            {
                "request": request,
                "user": user,
                "title": f"User: {user.name}"
            }
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"User detail page error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/admin", response_class=HTMLResponse)
async def admin_page(request: Request):
    return templates.TemplateResponse(
        "admin.html",
        {"request": request, "title": "Administration"}
    )


@app.get("/api-docs", include_in_schema=False)
async def api_docs_redirect():
    return RedirectResponse(url="/docs")


# Task Management Endpoints
@app.post("/api/tasks/fetch-users", response_model=TaskResponse)
async def trigger_fetch_users(background_tasks: BackgroundTasks):
    try:
        logger.info("Starting async user fetch task execution")
        # Use async execution now that routing is fixed
        task = fetch_and_store_users.delay()

        return TaskResponse(
            task_id=task.id,
            message="User fetch task queued successfully",
            status="queued"
        )
    except Exception as e:
        logger.error(f"Failed to queue user fetch task: {str(e)}")
        # Fallback to synchronous execution
        try:
            logger.info("Falling back to synchronous execution")
            result = fetch_and_store_users.apply()
            return TaskResponse(
                task_id="sync-fallback",
                message=f"User fetch completed synchronously: {result.result}",
                status="completed"
            )
        except Exception as sync_e:
            logger.error(f"Both async and sync execution failed: {str(sync_e)}")
            raise HTTPException(status_code=500, detail=f"Failed to execute user fetch task: {str(sync_e)}")


@app.post("/api/tasks/fetch-addresses", response_model=TaskResponse)
async def trigger_fetch_addresses(background_tasks: BackgroundTasks):
    try:
        logger.info("Starting async address fetch task execution")
        # Use async execution now that routing is fixed
        task = fetch_and_store_addresses_for_users.delay()

        return TaskResponse(
            task_id=task.id,
            message="Address fetch task queued successfully",
            status="queued"
        )
    except Exception as e:
        logger.error(f"Failed to queue address fetch task: {str(e)}")
        # Fallback to synchronous execution
        try:
            logger.info("Falling back to synchronous execution")
            result = fetch_and_store_addresses_for_users.apply()
            return TaskResponse(
                task_id="sync-fallback",
                message=f"Address fetch completed synchronously: {result.result}",
                status="completed"
            )
        except Exception as sync_e:
            logger.error(f"Both async and sync execution failed: {str(sync_e)}")
            raise HTTPException(status_code=500, detail=f"Failed to execute address fetch task: {str(sync_e)}")


@app.post("/api/tasks/fetch-credit-cards", response_model=TaskResponse)
async def trigger_fetch_credit_cards(background_tasks: BackgroundTasks):
    try:
        logger.info("Starting async credit card fetch task execution")
        # Use async execution now that routing is fixed
        task = fetch_and_store_credit_cards_for_users.delay()

        return TaskResponse(
            task_id=task.id,
            message="Credit card fetch task queued successfully",
            status="queued"
        )
    except Exception as e:
        logger.error(f"Failed to queue credit card fetch task: {str(e)}")
        # Fallback to synchronous execution
        try:
            logger.info("Falling back to synchronous execution")
            result = fetch_and_store_credit_cards_for_users.apply()
            return TaskResponse(
                task_id="sync-fallback",
                message=f"Credit card fetch completed synchronously: {result.result}",
                status="completed"
            )
        except Exception as sync_e:
            logger.error(f"Both async and sync execution failed: {str(sync_e)}")
            raise HTTPException(status_code=500, detail=f"Failed to execute credit card fetch task: {str(sync_e)}")


@app.post("/api/tasks/fetch-all", response_model=List[TaskResponse])
async def trigger_fetch_all_data(background_tasks: BackgroundTasks):
    try:
        logger.info("Starting async execution of all fetch tasks")
        tasks = []

        try:
            # Queue all tasks asynchronously

            # Queue user task
            logger.info("Queueing user fetch task")
            user_task = fetch_and_store_users.delay()
            tasks.append(TaskResponse(
                task_id=user_task.id,
                message="User fetch task queued successfully",
                status="queued"
            ))

            # Queue address task
            logger.info("Queueing address fetch task")
            address_task = fetch_and_store_addresses_for_users.delay()
            tasks.append(TaskResponse(
                task_id=address_task.id,
                message="Address fetch task queued successfully",
                status="queued"
            ))

            # Queue credit card task
            logger.info("Queueing credit card fetch task")
            card_task = fetch_and_store_credit_cards_for_users.delay()
            tasks.append(TaskResponse(
                task_id=card_task.id,
                message="Credit card fetch task queued successfully",
                status="queued"
            ))

            logger.info("All fetch tasks queued successfully")
            return tasks

        except Exception as async_e:
            logger.error(f"Failed to queue async tasks: {str(async_e)}")
            logger.info("Falling back to synchronous execution")

            # Fallback to synchronous execution
            tasks = []

            # Run user task
            user_result = fetch_and_store_users.apply()
            tasks.append(TaskResponse(
                task_id="sync-user",
                message=f"User fetch completed: {user_result.result}",
                status="completed"
            ))

            # Run address task
            address_result = fetch_and_store_addresses_for_users.apply()
            tasks.append(TaskResponse(
                task_id="sync-address",
                message=f"Address fetch completed: {address_result.result}",
                status="completed"
            ))

            # Run credit card task
            card_result = fetch_and_store_credit_cards_for_users.apply()
            tasks.append(TaskResponse(
                task_id="sync-cards",
                message=f"Credit card fetch completed: {card_result.result}",
                status="completed"
            ))

            return tasks

    except Exception as e:
        logger.error(f"Failed to execute fetch all tasks: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to execute data fetch tasks: {str(e)}")


@app.post("/api/tasks/delete-all", response_model=List[DeleteResponse])
async def delete_all_data():
    try:
        logger.info("Starting deletion of all data")
        responses = []

        with db_manager.get_session() as session:
            # Count before deletion
            user_count = session.query(User).count()
            address_count = session.query(Address).count()
            card_count = session.query(CreditCard).count()

            # Delete in correct order due to foreign key constraints
            # First delete credit cards
            session.execute(delete(CreditCard))
            logger.info(f"Deleted {card_count} credit cards")

            # Then delete addresses
            session.execute(delete(Address))
            logger.info(f"Deleted {address_count} addresses")

            # Finally delete users
            session.execute(delete(User))
            logger.info(f"Deleted {user_count} users")

            session.commit()

            logger.info(f"Successfully deleted all data: {user_count} users, {address_count} addresses, {card_count} credit cards")

            responses.append(DeleteResponse(
                message=f"Successfully deleted all data: {user_count} users, {address_count} addresses, {card_count} credit cards",
                deleted_count=user_count + address_count + card_count,
                status="success"
            ))

            return responses
    except Exception as e:
        logger.error(f"Failed to delete all data: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to delete all data: {str(e)}")


# Data Management Endpoints
@app.delete("/api/users", response_model=DeleteResponse)
async def delete_all_users(db: Session = Depends(get_db_session)):
    try:
        # Count users before deletion
        user_count = db.query(User).count()

        # Delete all users (cascades to addresses and credit cards)
        db.execute(delete(User))
        db.commit()

        logger.info(f"Deleted {user_count} users and their related data")
        return DeleteResponse(
            message=f"Successfully deleted all users and their related data",
            deleted_count=user_count,
            status="success"
        )
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to delete users: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to delete users")


@app.delete("/api/users/{user_id}", response_model=DeleteResponse)
async def delete_user(user_id: int, db: Session = Depends(get_db_session)):
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        db.delete(user)
        db.commit()

        logger.info(f"Deleted user {user_id} and their related data")
        return DeleteResponse(
            message=f"Successfully deleted user {user_id} and their related data",
            deleted_count=1,
            status="success"
        )
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to delete user {user_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to delete user {user_id}")


@app.delete("/api/addresses", response_model=DeleteResponse)
async def delete_all_addresses(db: Session = Depends(get_db_session)):
    try:
        # Count addresses before deletion
        address_count = db.query(Address).count()

        # Delete all addresses
        db.execute(delete(Address))
        db.commit()

        logger.info(f"Deleted {address_count} addresses")
        return DeleteResponse(
            message=f"Successfully deleted all addresses",
            deleted_count=address_count,
            status="success"
        )
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to delete addresses: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to delete addresses")


@app.delete("/api/credit-cards", response_model=DeleteResponse)
async def delete_all_credit_cards(db: Session = Depends(get_db_session)):
    try:
        # Count credit cards before deletion
        card_count = db.query(CreditCard).count()

        # Delete all credit cards
        db.execute(delete(CreditCard))
        db.commit()

        logger.info(f"Deleted {card_count} credit cards")
        return DeleteResponse(
            message=f"Successfully deleted all credit cards",
            deleted_count=card_count,
            status="success"
        )
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to delete credit cards: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to delete credit cards")


@app.delete("/api/credit-cards/user/{user_id}", response_model=DeleteResponse)
async def delete_user_credit_cards(user_id: int, db: Session = Depends(get_db_session)):
    try:
        # Check if user exists
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        # Count and delete credit cards for the user
        card_count = db.query(CreditCard).filter(CreditCard.user_id == user_id).count()
        db.execute(delete(CreditCard).where(CreditCard.user_id == user_id))
        db.commit()

        logger.info(f"Deleted {card_count} credit cards for user {user_id}")
        return DeleteResponse(
            message=f"Successfully deleted {card_count} credit cards for user {user_id}",
            deleted_count=card_count,
            status="success"
        )
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to delete credit cards for user {user_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to delete credit cards for user {user_id}")


def _get_statistics(db: Session) -> dict:
    total_users = db.query(User).count()
    total_addresses = db.query(Address).count()
    total_credit_cards = db.query(CreditCard).count()

    # Users with addresses and credit cards
    users_with_addresses = db.query(User).join(Address).distinct().count()
    users_with_cards = db.query(User).join(CreditCard).distinct().count()

    # Average counts
    avg_addresses_per_user = db.query(func.avg(
        db.query(Address).filter(Address.user_id == User.id).count()
    )).scalar() or 0

    avg_cards_per_user = db.query(func.avg(
        db.query(CreditCard).filter(CreditCard.user_id == User.id).count()
    )).scalar() or 0

    return {
        "total_users": total_users,
        "total_addresses": total_addresses,
        "total_credit_cards": total_credit_cards,
        "users_with_addresses": users_with_addresses,
        "users_with_cards": users_with_cards,
        "avg_addresses_per_user": round(float(avg_addresses_per_user), 2),
        "avg_cards_per_user": round(float(avg_cards_per_user), 2),
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
