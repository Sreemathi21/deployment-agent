from pydantic import BaseModel
from typing import Optional, Dict


class DeploymentRequest(BaseModel):

    # =====================================
    # Application
    # =====================================

    app_name: str

    image_name: str

    replicas: int = 1

    container_port: int = 8000

    service_port: int = 80

    node_port: Optional[int] = None


    # =====================================
    # ConfigMap
    # =====================================

    config_data: Optional[Dict[str, str]] = None


    # =====================================
    # Secret
    # =====================================

    secret_data: Optional[Dict[str, str]] = None


    # =====================================
    # Persistent Volume
    # =====================================

    storage_size: str = "1Gi"


    # =====================================
    # Stateful Database
    # =====================================

    database_name: Optional[str] = None

    database_image: str = "mysql:8"

    database_port: int = 3306


    # =====================================
    # Ingress
    # =====================================

    enable_ingress: bool = False

    host: Optional[str] = None