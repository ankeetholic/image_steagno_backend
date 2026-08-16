from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database.database import get_db
from app.models.history import History
from app.schemas.response import HistoryItemResponse
from app.schemas.request import HistoryCreate
from typing import Optional
from app.core.logger import logger
from app.core.security import get_current_user
from app.models.user import User

router = APIRouter(prefix="/history", tags=["History"])


@router.get("", response_model=List[HistoryItemResponse])
def get_all_history(
    user_id: Optional[int] = None, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Fetches all steganography execution records ordered by newest first, filtered by user if provided."""
    query = db.query(History)
    if user_id is not None:
        if current_user.id != user_id:
            raise HTTPException(status_code=403, detail="Not authorized")
        query = query.filter(History.user_id == user_id)
    else:
        # If no user_id is specified, only return the current user's history for safety
        query = query.filter(History.user_id == current_user.id)
        
    records = query.order_by(History.id.desc()).all()
    return records

@router.get("/{user_id}", response_model=List[HistoryItemResponse])
async def get_user_history(
    user_id: int, 
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Fetch history for a specific user.
    """
    if current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to view this user's history")
        
    items = db.query(History)\
        .filter(History.user_id == user_id)\
        .order_by(History.id.desc())\
        .limit(limit)\
        .all()
    return items

@router.post("", response_model=HistoryItemResponse, status_code=status.HTTP_201_CREATED)
def create_history_item(
    item: HistoryCreate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Creates a steganography history record manually (e.g. from frontend offline simulation)."""
    new_record = History(
        user_id=current_user.id,
        type=item.type,
        source_encode_id=item.sourceEncodeId,
        cover_image=item.coverUrl,
        secret_image=item.secretUrl,
        stego_image=item.stegoUrl,
        decoded_image=None,  # Handled based on type if needed
        selected_resolution="128x128",
        processing_time=item.inferenceTime or 0.0,
        status="success"
    )
    if item.type == 'decode':
        new_record.decoded_image = item.secretUrl
        new_record.stego_image = item.stegoUrl
        new_record.cover_image = None
        new_record.secret_image = None

    db.add(new_record)
    db.commit()
    db.refresh(new_record)
    return new_record


@router.delete("/{history_id}", status_code=status.HTTP_200_OK)
def delete_history_item(history_id: int, db: Session = Depends(get_db)):
    """Deletes a steganography history record by ID."""
    record = db.query(History).filter(History.id == history_id).first()
    if not record:
        raise HTTPException(
            status_code=404,
            detail=f"History record with ID {history_id} not found."
        )

    db.delete(record)
    db.commit()
    logger.info(f"Deleted history record ID: {history_id}")
    return {"message": f"Successfully deleted history record {history_id}"}
