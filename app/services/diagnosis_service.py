class DiagnosisService:

    def analyze_pods(self, pods, kubernetes):

        problems = []

        for pod in pods:

            status = pod["container_status"]

            if status not in [
                "CrashLoopBackOff",
                "ImagePullBackOff",
                "ErrImagePull",
                "CreateContainerConfigError",
                "CreateContainerError",
                "Error",
                "OOMKilled",
                "ContainerCreating"
            ]:
                continue

            log_response = kubernetes.get_pod_logs(
                pod["name"]
            )

            logs = ""

            if log_response["status"] == "success":
                logs = log_response["logs"]

            problems.append({

                "pod": pod["name"],

                "status": status,

                "logs": logs,

                "suggestion": self.generate_solution(
                    status,
                    logs
                )

            })

        return problems


    def generate_solution(self, status, logs):

        text = logs.lower()

        if status == "ImagePullBackOff":
            return "Docker image cannot be pulled. Verify image name, tag and registry permissions."

        if status == "ErrImagePull":
            return "Image pull failed. Check Docker Hub repository and credentials."

        if status == "ContainerCreating":
            return "Container is still starting. Wait a few seconds and check again."

        if status == "OOMKilled":
            return "Container exceeded memory limit. Increase memory resources."

        if status == "CreateContainerConfigError":
            return "Configuration error. Check ConfigMap, Secret and environment variables."

        if "modulenotfounderror" in text:
            return "Missing Python dependency. Install it in requirements.txt and rebuild Docker image."

        if "no module named" in text:
            return "Python package missing from Docker image."

        if "connection refused" in text:
            return "Application cannot connect to backend, database or another service."

        if "address already in use" in text:
            return "Port conflict inside container."

        if "permission denied" in text:
            return "Permission problem. Check file permissions or security context."

        if "crashloopbackoff" in text:
            return "Application is repeatedly crashing. Inspect startup logs."

        if "mysql" in text:
            return "Unable to connect to MySQL."

        if "postgres" in text:
            return "Unable to connect to PostgreSQL."

        if "redis" in text:
            return "Unable to connect to Redis."

        return "Inspect application logs to identify the startup failure."