from fastapi import APIRouter

from backend.models.agent import AgentRequest, AgentResponse
from backend.models.response import APIResponse
from backend.workflows.financial_workflow import run_financial_workflow

router = APIRouter(
    prefix="/agents",
    tags=["Multi-Agent System"],
)


@router.post(
    "/chat",
    response_model=APIResponse[AgentResponse],
)
def agent_chat(
    request: AgentRequest,
) -> APIResponse[AgentResponse]:

    result = run_financial_workflow(request.message)

    response = AgentResponse.model_validate(result)

    return APIResponse[AgentResponse](
        success=True,
        message="Agent workflow processed",
        data=response,
    )
