import os
import yaml
import base64


class YAMLGenerator:
    """
    Generates Kubernetes YAML manifests.
    """

    def __init__(self):

        self.base_path = "generated_manifests"

        os.makedirs(
            self.base_path,
            exist_ok=True
        )

    # =========================================
    # Deployment YAML
    # =========================================

    def generate_deployment(
        self,
        app_name,
        image,
        replicas,
        container_port
    ):

        return {

            "apiVersion": "apps/v1",

            "kind": "Deployment",

            "metadata": {
                "name": app_name
            },

            "spec": {

                "replicas": replicas,

                "selector": {
                    "matchLabels": {
                        "app": app_name
                    }
                },

                "template": {

                    "metadata": {
                        "labels": {
                            "app": app_name
                        }
                    },

                    "spec": {

                        "containers": [

                            {

                                "name": app_name,

                                "image": image,

                                "ports": [

                                    {
                                        "containerPort": container_port
                                    }

                                ]

                            }

                        ]

                    }

                }

            }

        }

    # =========================================
    # Service YAML
    # =========================================

    def generate_service(
        self,
        app_name,
        service_port,
        container_port
    ):

        return {

            "apiVersion": "v1",

            "kind": "Service",

            "metadata": {

                "name": f"{app_name}-service"

            },

            "spec": {

                "selector": {

                    "app": app_name

                },

                "ports": [

                    {

                        "port": service_port,

                        "targetPort": container_port

                    }

                ],

                "type": "NodePort"

            }

        }

    # =========================================
    # ConfigMap YAML
    # =========================================

    def generate_configmap(
        self,
        app_name,
        config_data=None
    ):

        return {

            "apiVersion": "v1",

            "kind": "ConfigMap",

            "metadata": {

                "name": f"{app_name}-config"

            },

            "data": config_data or {}

        }

    # =========================================
    # Secret YAML
    # =========================================

    def generate_secret(
        self,
        app_name,
        secret_data=None
    ):

        encoded = {}

        if secret_data:

            for key, value in secret_data.items():

                encoded[key] = base64.b64encode(
                    value.encode()
                ).decode()

        return {

            "apiVersion": "v1",

            "kind": "Secret",

            "metadata": {

                "name": f"{app_name}-secret"

            },

            "type": "Opaque",

            "data": encoded

        }

    # =========================================
    # PVC YAML
    # =========================================

    def generate_pvc(
        self,
        app_name,
        storage="1Gi"
    ):

        return {

            "apiVersion": "v1",

            "kind": "PersistentVolumeClaim",

            "metadata": {

                "name": f"{app_name}-pvc"

            },

            "spec": {

                "accessModes": [

                    "ReadWriteOnce"

                ],

                "resources": {

                    "requests": {

                        "storage": storage

                    }

                }

            }

        }

        # =========================================
    # StatefulSet YAML
    # =========================================

    def generate_statefulset(
        self,
        app_name,
        image,
        replicas,
        container_port
    ):

        return {

            "apiVersion": "apps/v1",

            "kind": "StatefulSet",

            "metadata": {

                "name": app_name

            },

            "spec": {

                "serviceName": f"{app_name}-service",

                "replicas": replicas,

                "selector": {

                    "matchLabels": {

                        "app": app_name

                    }

                },

                "template": {

                    "metadata": {

                        "labels": {

                            "app": app_name

                        }

                    },

                    "spec": {

                        "containers": [

                            {

                                "name": app_name,

                                "image": image,

                                "ports": [

                                    {

                                        "containerPort": container_port

                                    }

                                ]

                            }

                        ]

                    }

                }

            }

        }

    # =========================================
    # Ingress YAML
    # =========================================

    def generate_ingress(
        self,
        app_name,
        service_port
    ):

        return {

            "apiVersion": "networking.k8s.io/v1",

            "kind": "Ingress",

            "metadata": {

                "name": f"{app_name}-ingress"

            },

            "spec": {

                "rules": [

                    {

                        "http": {

                            "paths": [

                                {

                                    "path": "/",

                                    "pathType": "Prefix",

                                    "backend": {

                                        "service": {

                                            "name": f"{app_name}-service",

                                            "port": {

                                                "number": service_port

                                            }

                                        }

                                    }

                                }

                            ]

                        }

                    }

                ]

            }

        }

    # =========================================
    # Save YAML
    # =========================================

    def save_yaml(
        self,
        data,
        app_name,
        filename
    ):

        directory = os.path.join(
            self.base_path,
            app_name
        )

        os.makedirs(
            directory,
            exist_ok=True
        )

        path = os.path.join(
            directory,
            filename
        )

        with open(path, "w") as file:

            yaml.dump(
                data,
                file,
                sort_keys=False
            )

        return path

    # =========================================
    # Generate Complete Manifest
    # =========================================

    def generate_manifest(
        self,
        app_name,
        image,
        replicas,
        container_port,
        service_port,
        node_port=None,
        config_data=None,
        secret_data=None,
        storage="1Gi"
    ):

        deployment = self.generate_deployment(
            app_name,
            image,
            replicas,
            container_port
        )

        service = self.generate_service(
            app_name,
            service_port,
            container_port
        )

        configmap = self.generate_configmap(
            app_name,
            config_data
        )

        secret = self.generate_secret(
            app_name,
            secret_data
        )

        pvc = self.generate_pvc(
            app_name,
            storage
        )

        statefulset = self.generate_statefulset(
            app_name,
            image,
            replicas,
            container_port
        )

        ingress = self.generate_ingress(
            app_name,
            service_port
        )

        deployment_file = self.save_yaml(
            deployment,
            app_name,
            "deployment.yaml"
        )

        service_file = self.save_yaml(
            service,
            app_name,
            "service.yaml"
        )

        configmap_file = self.save_yaml(
            configmap,
            app_name,
            "configmap.yaml"
        )

        secret_file = self.save_yaml(
            secret,
            app_name,
            "secret.yaml"
        )

        pvc_file = self.save_yaml(
            pvc,
            app_name,
            "pvc.yaml"
        )

        statefulset_file = self.save_yaml(
            statefulset,
            app_name,
            "statefulset.yaml"
        )

        ingress_file = self.save_yaml(
            ingress,
            app_name,
            "ingress.yaml"
        )

        return {

            "deployment": deployment_file,

            "service": service_file,

            "configmap": configmap_file,

            "secret": secret_file,

            "pvc": pvc_file,

            "statefulset": statefulset_file,

            "ingress": ingress_file

        }