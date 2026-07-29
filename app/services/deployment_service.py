import time

from app.tools.kubernetes_tool import KubernetesTool
from app.services.diagnosis_service import DiagnosisService
from app.generators.yaml_generator import YAMLGenerator


class DeploymentService:
    """
    Deployment Workflow

    1. Check Kubernetes Cluster
    2. Generate Deployment & Service YAML
    3. Apply Deployment
    4. Apply Service
    5. Wait for Pods
    6. Verify Deployment
    7. Diagnose Failed Pods
    """

    def __init__(self):

        self.kubernetes = KubernetesTool()
        self.diagnosis = DiagnosisService()
        self.generator = YAMLGenerator()

    def deploy_application(self, request):

        # ==========================================
        # Step 1 : Check Cluster
        # ==========================================

        cluster = self.kubernetes.cluster_available()

        if cluster["status"] == "failed":
            return cluster

        # ==========================================
        # Step 2 : Generate YAML
        # ==========================================

        manifest = self.generator.generate_manifest(

            app_name=request.app_name,

            image=request.image_name,

            replicas=request.replicas,

            container_port=request.container_port,

            service_port=request.service_port,

            node_port=getattr(
                request,
                "node_port",
                None
            )

        )

        # ==========================================
        # Step 3 : Deploy Application
        # ==========================================

        deployment = self.kubernetes.apply_yaml(
            manifest["deployment"]
        )

        if deployment["status"] == "failed":
            return deployment

        # ==========================================
        # Step 4 : Create Service
        # ==========================================

        service = self.kubernetes.apply_yaml(
            manifest["service"]
        )

        if service["status"] == "failed":
            return service

        # ==========================================
        # Step 5 : Wait until Pods appear
        # ==========================================

        for _ in range(10):

            pods = self.kubernetes.get_pods()

            app_pods = [

                pod

                for pod in pods["pods"]

                if pod["name"].startswith(request.app_name)

            ]

            if len(app_pods) >= request.replicas:
                break

            time.sleep(2)

        # ==========================================
        # Step 6 : Diagnosis
        # ==========================================

        diagnosis = self.diagnosis.analyze_pods(

            app_pods,

            self.kubernetes

        )

        # ==========================================
        # Step 7 : Fetch Service Details
        # ==========================================

        services = self.kubernetes.get_services()

        app_service = None

        if services["status"] == "success":

            for svc in services["services"]:

                if svc["name"] == f"{request.app_name}-service":

                    app_service = svc

                    break

        # ==========================================
        # Final Response
        # ==========================================

        return {

            "status": "success",

            "application": request.app_name,

            "cluster": cluster["nodes"],

            "deployment": {

                "name": deployment["name"],

                "action": deployment["action"]

            },

            "service": app_service,

            "pods": app_pods,

            "diagnosis": diagnosis,

            "generated_manifests": manifest

        }