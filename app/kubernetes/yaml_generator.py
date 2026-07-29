import os
import yaml


class YAMLGenerator:
    """
    Generates Kubernetes manifests.

    Supports:
    - Deployment
    - Service
    - ConfigMap
    - Secret
    - PVC
    - StatefulSet
    - Ingress
    """

    def __init__(self):

        self.base_path = "generated_manifests"

        os.makedirs(
            self.base_path,
            exist_ok=True
        )


    # =====================================================
    # Deployment
    # =====================================================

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

                        "restartPolicy": "Always",

                        "containers": [

                            {

                                "name": app_name,

                                "image": image,

                                "imagePullPolicy": "Always",

                                "ports": [

                                    {

                                        "containerPort": container_port

                                    }

                                ],


                                # Inject ConfigMap and Secret

                                "envFrom": [

                                    {

                                        "configMapRef": {

                                            "name": f"{app_name}-config"

                                        }

                                    },

                                    {

                                        "secretRef": {

                                            "name": f"{app_name}-secret"

                                        }

                                    }

                                ]

                            }

                        ]

                    }

                }

            }

        }



    # =====================================================
    # Service
    # =====================================================

    def generate_service(
        self,
        app_name,
        service_port,
        container_port,
        node_port=None
    ):

        service = {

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


        if node_port:

            service["spec"]["ports"][0]["nodePort"] = node_port


        return service



    # =====================================================
    # ConfigMap
    # =====================================================

    def generate_configmap(
        self,
        app_name,
        data=None
    ):


        if data is None:

            data = {

                "APP_NAME": app_name,

                "APP_ENV": "production",

                "LOG_LEVEL": "INFO"

            }


        return {

            "apiVersion": "v1",

            "kind": "ConfigMap",

            "metadata": {

                "name": f"{app_name}-config"

            },


            "data": data

        }




    # =====================================================
    # Secret
    # =====================================================

    def generate_secret(
        self,
        app_name,
        data=None
    ):


        if data is None:

            data = {

                "DB_HOST": "mysql",

                "DB_PORT": "3306",

                "DB_NAME": "appdb",

                "DB_USER": "root",

                "DB_PASSWORD": "password"

            }


        return {

            "apiVersion": "v1",

            "kind": "Secret",

            "metadata": {

                "name": f"{app_name}-secret"

            },


            "type": "Opaque",


            "stringData": data

        }



    # =====================================================
    # PVC
    # =====================================================

    def generate_pvc(
        self,
        app_name,
        storage="5Gi"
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




    # =====================================================
    # MySQL StatefulSet
    # =====================================================

    def generate_statefulset(self):

        return {

            "apiVersion": "apps/v1",

            "kind": "StatefulSet",

            "metadata": {

                "name": "mysql"

            },


            "spec": {

                "serviceName": "mysql",

                "replicas": 1,


                "selector": {

                    "matchLabels": {

                        "app": "mysql"

                    }

                },


                "template": {

                    "metadata": {

                        "labels": {

                            "app": "mysql"

                        }

                    },


                    "spec": {


                        "containers": [

                            {

                                "name": "mysql",

                                "image": "mysql:8",

                                "imagePullPolicy": "IfNotPresent",


                                "ports": [

                                    {

                                        "containerPort":3306

                                    }

                                ],


                                "env": [

                                    {

                                        "name":"MYSQL_ROOT_PASSWORD",

                                        "value":"password"

                                    }

                                ]

                            }

                        ]

                    }

                }

            }

        }



    # =====================================================
    # Ingress
    # =====================================================

    def generate_ingress(
        self,
        app_name,
        service_port
    ):


        return {

            "apiVersion":"networking.k8s.io/v1",

            "kind":"Ingress",

            "metadata":{

                "name":f"{app_name}-ingress"

            },


            "spec":{

                "rules":[

                    {

                        "http":{

                            "paths":[

                                {

                                    "path":"/",

                                    "pathType":"Prefix",

                                    "backend":{

                                        "service":{

                                            "name":f"{app_name}-service",

                                            "port":{

                                                "number":service_port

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




    # =====================================================
    # Save YAML
    # =====================================================

    def save_yaml(
        self,
        data,
        app_name,
        filename
    ):


        directory=os.path.join(

            self.base_path,

            app_name

        )


        os.makedirs(

            directory,

            exist_ok=True

        )


        path=os.path.join(

            directory,

            filename

        )


        with open(path,"w") as file:

            yaml.dump(

                data,

                file,

                sort_keys=False

            )


        return path




    # =====================================================
    # Generate Complete Manifest
    # =====================================================

    def generate_manifest(
        self,
        app_name,
        image,
        replicas,
        container_port,
        service_port,
        node_port=None
    ):


        deployment=self.generate_deployment(

            app_name,

            image,

            replicas,

            container_port

        )


        service=self.generate_service(

            app_name,

            service_port,

            container_port,

            node_port

        )


        configmap=self.generate_configmap(

            app_name

        )


        secret=self.generate_secret(

            app_name

        )


        pvc=self.generate_pvc(

            app_name

        )


        statefulset=self.generate_statefulset()


        ingress=self.generate_ingress(

            app_name,

            service_port

        )



        return {


            "deployment":self.save_yaml(

                deployment,

                app_name,

                "deployment.yaml"

            ),


            "service":self.save_yaml(

                service,

                app_name,

                "service.yaml"

            ),


            "configmap":self.save_yaml(

                configmap,

                app_name,

                "configmap.yaml"

            ),


            "secret":self.save_yaml(

                secret,

                app_name,

                "secret.yaml"

            ),


            "pvc":self.save_yaml(

                pvc,

                app_name,

                "pvc.yaml"

            ),


            "statefulset":self.save_yaml(

                statefulset,

                app_name,

                "statefulset.yaml"

            ),


            "ingress":self.save_yaml(

                ingress,

                app_name,

                "ingress.yaml"

            )

        }