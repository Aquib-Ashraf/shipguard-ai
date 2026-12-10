from fastapi import APIRouter, Response

from app.schemas.test_plan import TestPlan

from app.devtools.demoshop_suite import (
    build_demoshop_plan,
)


router = APIRouter(
    prefix="/dev",
    tags=["Development Testing"],
)


@router.get(
    "/demoshop-test-plan",
    response_model=TestPlan,
    summary="Retrieve the DemoShop development test plan",
)
async def get_demoshop_test_plan(
    response: Response,
) -> TestPlan:

    response.headers["Cache-Control"] = "no-store"

    return build_demoshop_plan()
