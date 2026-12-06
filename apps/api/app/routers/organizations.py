from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from ..deps import get_user_session
from ..schemas import OrganizationCreate, OrganizationList, OrganizationRead
from ..security import Principal, require_principal
router = APIRouter(prefix="/v1/organizations", tags=["organizations"])
@router.get("", response_model=OrganizationList)
async def list_organizations(principal: Principal = Depends(require_principal), session: AsyncSession = Depends(get_user_session)):
    result = await session.execute(text("""SELECT o.id,o.name,o.currency,m.role,o.created_at FROM public.organizations o JOIN public.memberships m ON m.organization_id=o.id WHERE m.user_id=:user_id ORDER BY o.created_at DESC"""), {"user_id":principal.user_id})
    return {"items":[dict(row) for row in result.mappings().all()]}
@router.post("", response_model=OrganizationRead, status_code=status.HTTP_201_CREATED)
async def create_organization(payload: OrganizationCreate, principal: Principal = Depends(require_principal), session: AsyncSession = Depends(get_user_session)):
    result = await session.execute(text("""INSERT INTO public.organizations(name,currency,created_by) VALUES(:name,:currency,:user_id) RETURNING id,name,currency,created_at"""), {"name":payload.name,"currency":payload.currency,"user_id":principal.user_id})
    organization = dict(result.mappings().one())
    await session.execute(text("INSERT INTO public.memberships(organization_id,user_id,role) VALUES(:org_id,:user_id,'owner')"), {"org_id":organization["id"],"user_id":principal.user_id})
    return {**organization,"role":"owner"}
@router.get("/{organization_id}", response_model=OrganizationRead)
async def get_organization(organization_id: UUID, principal: Principal = Depends(require_principal), session: AsyncSession = Depends(get_user_session)):
    result = await session.execute(text("""SELECT o.id,o.name,o.currency,m.role,o.created_at FROM public.organizations o JOIN public.memberships m ON m.organization_id=o.id WHERE o.id=:org_id AND m.user_id=:user_id"""), {"org_id":organization_id,"user_id":principal.user_id})
    row=result.mappings().first()
    if row is None: raise HTTPException(status_code=404, detail="Organization not found")
    return dict(row)
