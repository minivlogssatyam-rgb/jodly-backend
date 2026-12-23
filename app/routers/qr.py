import io, base64
import qrcode
from fastapi import APIRouter, Depends
from ..schemas import QRIn
from ..auth import current_user
from ..models import User

router = APIRouter(prefix="/qr", tags=["qr"])


@router.post("")
def make_qr(body: QRIn, _: User = Depends(current_user)):
    img = qrcode.make(body.text)
        buf = io.BytesIO()
            img.save(buf, format="PNG")
                b64 = base64.b64encode(buf.getvalue()).decode("ascii")
                    return {"png_base64": b64}