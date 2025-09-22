from fastapi import APIRouter
from fastapi.responses import JSONResponse

router = APIRouter(prefix="/expenses", tags=["expenses"])
analytics_router = APIRouter(prefix="/analytics", tags=["analytics"])  # re-exported in main


@router.post("")
def create_expense():
    return JSONResponse({"detail": "Not Implemented"}, status_code=501)


@router.get("")
def list_expenses():
    return JSONResponse({"detail": "Not Implemented"}, status_code=501)


@router.get("/{expense_id}")
def get_expense(expense_id: int):
    return JSONResponse({"detail": "Not Implemented"}, status_code=501)


@router.put("/{expense_id}")
def put_expense(expense_id: int):
    return JSONResponse({"detail": "Not Implemented"}, status_code=501)


@router.patch("/{expense_id}")
def patch_expense(expense_id: int):
    return JSONResponse({"detail": "Not Implemented"}, status_code=501)


@router.delete("/{expense_id}")
def delete_expense(expense_id: int):
    return JSONResponse({"detail": "Not Implemented"}, status_code=501)


@analytics_router.get("/summary")
def summary():
    return JSONResponse({"detail": "Not Implemented"}, status_code=501)

