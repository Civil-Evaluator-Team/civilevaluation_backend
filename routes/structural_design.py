from fastapi import APIRouter, Depends, HTTPException

from models.user import User
from routes.auth import get_current_user
from schemas.structural_design import NBCLoadCombinationRequest
from services.structural_design import DESIGN_ENGINE_VERSION, DESIGN_WORKFLOWS, nbc105_2025_load_combinations

router = APIRouter()


@router.get("/structural-design/standards")
def structural_design_standards(_user: User = Depends(get_current_user)):
    return {
        "default_jurisdiction": "NP",
        "concrete_standard": "NBC 110:1994 (Nepal amendments to IS 456:1978)",
        "seismic_standard": "NBC 105:2025 (Second Revision)",
        "engine_version": DESIGN_ENGINE_VERSION,
        "workflows": DESIGN_WORKFLOWS,
        "status": "foundation_available_member_design_in_development",
    }


@router.post("/structural-design/load-combinations/preview")
def preview_nbc_load_combinations(payload: NBCLoadCombinationRequest, _user: User = Depends(get_current_user)):
    try:
        return nbc105_2025_load_combinations(**payload.model_dump())
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))