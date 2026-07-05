from fastapi import FastAPI, status, HTTPException
from fastapi.requests import Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from datetime import datetime, timezone
from typing import Any

app = FastAPI()

promo_codes_db = {
    "SUMMER25": {"code": "SUMMER25", "discount_rate": 0.15, "max_budget": 50000000, "is_active": True},
    "WELCOME50": {"code": "WELCOME50", "discount_rate": 0.50, "max_budget": 10000000, "is_active": False}
}

class PromoInternal(BaseModel):
    code: str
    discount_rate: float
    max_budget: int
    is_active: bool
    
class PromoPublic(BaseModel):
    code: str
    discount_rate: float 
    
def format_error_for_all(status_code: int, data: Any, error: str, message: str, path:str):
    return JSONResponse(
        status_code= status_code,
        content={
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "status_code": status_code,
            "data": data,
            "error_name": error,
            "message": message,
            "path": path
        }
    )
@app.exception_handler(HTTPException)
async def http_exception_handler(request:Request, exc:HTTPException):
    return format_error_for_all(
        status_code=exc.status_code,
        error="NOT_FOUND" if exc.status_code == 404 else "BAD_REQUEST",
        data= None,
        message= str(exc.detail),
        path= request.url.path
    )
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc:Exception):
    return format_error_for_all(
        status_code=500,
        error="Internal Server Error",
        message="Hệ thống gặp sự cố bất ngờ. Vui lòng thử lại sau.",
        data= None,
        path=request.url.path
    )
@app.get("/promos/{code}")
async def get_the_promocode(code:str, request:Request):
    the_promo = next((promo for key, promo in promo_codes_db.items() if key == code), None)
    if the_promo is None:
        raise HTTPException(
            status_code= status.HTTP_404_NOT_FOUND,
            detail="Mã giảm giá không tồn tại"
        )
    if not the_promo["is_active"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mã giảm giá đã hết hạn sử dụng"
        )
    the_promo["is_active"] = not the_promo["is_active"]
    return format_error_for_all(
        status_code=status.HTTP_200_OK,
        error= "Không có",
        data= the_promo,
        message="Cập nhập phần tử thành công !",
        path=request.url.path
    )