from fastapi import APIRouter

from app.schemas.deployment_schema import DeploymentRequest
from app.services.deployment_service import DeploymentService

router = APIRouter()

service = DeploymentService()


@router.get("/")
def root():

    return "Deployment Agent Running"


@router.get("/health")
def health():

    return {

        "status": "healthy"

    }


@router.post("/deployment/deploy")
def deploy(request: DeploymentRequest):

    return service.deploy_application(request)