from kubernetes import client, config
from kubernetes.client.exceptions import ApiException
import yaml


class KubernetesTool:
    """
    Kubernetes Operations

    Supports:
    - Cluster availability
    - Deployment create/update
    - Service create/update
    - ConfigMap
    - Secret
    - PVC
    - Ingress
    - Pod monitoring
    - Pod logs
    """

    def __init__(self):

        try:

            config.load_kube_config()

            self.apps = client.AppsV1Api()

            self.core = client.CoreV1Api()

            self.networking = client.NetworkingV1Api()


        except Exception:

            self.apps = None
            self.core = None
            self.networking = None



    # =====================================================
    # Cluster Check
    # =====================================================

    def cluster_available(self):

        if self.core is None:

            return {

                "status":"failed",

                "message":"Kubernetes unavailable"

            }


        try:

            nodes=self.core.list_node()

            result=[]


            for node in nodes.items:

                ready="Unknown"


                for condition in node.status.conditions:

                    if condition.type=="Ready":

                        ready=condition.status


                result.append({

                    "name":node.metadata.name,

                    "status":"Ready" if ready=="True" else "Not Ready"

                })


            return {

                "status":"success",

                "nodes":result

            }


        except Exception as e:


            return {

                "status":"failed",

                "message":str(e)

            }




    # =====================================================
    # NodePort Generator
    # =====================================================

    def get_available_node_port(self):

        try:

            services=self.core.list_service_for_all_namespaces()

            used=set()


            for service in services.items:

                if service.spec.ports:

                    for port in service.spec.ports:

                        if port.node_port:

                            used.add(port.node_port)



            for port in range(30000,32767):

                if port not in used:

                    return port



            return 30000



        except Exception:

            return 30000




    # =====================================================
    # Apply YAML
    # =====================================================

    def apply_yaml(self,file_path):


        namespace="default"


        try:


            with open(file_path,"r") as file:

                data=yaml.safe_load(file)



            kind=data["kind"]

            name=data["metadata"]["name"]




            # =================================================
            # Deployment
            # =================================================


            if kind=="Deployment":


                container=data["spec"]["template"]["spec"]["containers"][0]



                env_from=[]



                # ConfigMap support

                for env in container.get("envFrom",[]):


                    if "configMapRef" in env:


                        env_from.append(

                            client.V1EnvFromSource(

                                config_map_ref=client.V1ConfigMapEnvSource(

                                    name=env["configMapRef"]["name"]

                                )

                            )

                        )


                    if "secretRef" in env:


                        env_from.append(

                            client.V1EnvFromSource(

                                secret_ref=client.V1SecretEnvSource(

                                    name=env["secretRef"]["name"]

                                )

                            )

                        )






                k8s_container=client.V1Container(


                    name=container["name"],


                    image=container["image"],


                    image_pull_policy=container.get(

                        "imagePullPolicy",

                        "Always"

                    ),


                    ports=[

                        client.V1ContainerPort(

                            container_port=

                            container["ports"][0]["containerPort"]

                        )

                    ],


                    env_from=env_from

                )





                deployment=client.V1Deployment(


                    metadata=client.V1ObjectMeta(

                        name=name

                    ),


                    spec=client.V1DeploymentSpec(


                        replicas=data["spec"].get(

                            "replicas",

                            1

                        ),


                        selector=client.V1LabelSelector(

                            match_labels=

                            data["spec"]["selector"]["matchLabels"]

                        ),


                        template=client.V1PodTemplateSpec(


                            metadata=client.V1ObjectMeta(

                                labels=

                                data["spec"]["template"]["metadata"]["labels"]

                            ),


                            spec=client.V1PodSpec(


                                restart_policy="Always",


                                containers=[

                                    k8s_container

                                ]

                            )

                        )

                    )

                )





                try:


                    self.apps.create_namespaced_deployment(

                        namespace,

                        deployment

                    )


                    action="created"



                except ApiException as e:


                    if e.status==409:


                        self.apps.replace_namespaced_deployment(

                            name,

                            namespace,

                            deployment

                        )


                        action="updated"


                    else:

                        raise e






            # =================================================
            # Service
            # =================================================


            elif kind=="Service":


                port=data["spec"]["ports"][0]



                service=client.V1Service(


                    metadata=client.V1ObjectMeta(

                        name=name

                    ),


                    spec=client.V1ServiceSpec(


                        selector=data["spec"]["selector"],


                        type="NodePort",


                        ports=[

                            client.V1ServicePort(

                                port=port["port"],

                                target_port=port["targetPort"],

                                node_port=

                                port.get(

                                    "nodePort",

                                    self.get_available_node_port()

                                )

                            )

                        ]

                    )

                )



                try:


                    self.core.create_namespaced_service(

                        namespace,

                        service

                    )


                    action="created"



                except ApiException as e:


                    if e.status==409:


                        self.core.replace_namespaced_service(

                            name,

                            namespace,

                            service

                        )


                        action="updated"



                    else:

                        raise e






            # =================================================
            # ConfigMap
            # =================================================


            elif kind=="ConfigMap":


                obj=client.V1ConfigMap(


                    metadata=client.V1ObjectMeta(

                        name=name

                    ),


                    data=data.get(

                        "data",

                        {}

                    )

                )


                try:


                    self.core.create_namespaced_config_map(

                        namespace,

                        obj

                    )


                    action="created"



                except ApiException as e:


                    if e.status==409:


                        self.core.replace_namespaced_config_map(

                            name,

                            namespace,

                            obj

                        )


                        action="updated"



                    else:

                        raise e






            # =================================================
            # Secret
            # =================================================


            elif kind=="Secret":


                obj=client.V1Secret(


                    metadata=client.V1ObjectMeta(

                        name=name

                    ),


                    string_data=data.get(

                        "stringData",

                        {}

                    ),


                    type="Opaque"

                )


                try:


                    self.core.create_namespaced_secret(

                        namespace,

                        obj

                    )


                    action="created"



                except ApiException as e:


                    if e.status==409:


                        self.core.replace_namespaced_secret(

                            name,

                            namespace,

                            obj

                        )


                        action="updated"



                    else:

                        raise e




            else:


                return {


                    "status":"failed",

                    "message":f"Unsupported resource {kind}"

                }





            return {


                "status":"success",

                "resource":kind,

                "name":name,

                "action":action

            }



        except Exception as e:


            return {


                "status":"failed",

                "message":str(e)

            }




    # =====================================================
    # Pods
    # =====================================================


    def get_pods(self):


        try:


            pods=self.core.list_namespaced_pod(

                "default"

            )


            result=[]



            for pod in pods.items:


                state="Unknown"


                if pod.status.container_statuses:


                    c=pod.status.container_statuses[0]


                    if c.ready:

                        state="Running"


                    elif c.state.waiting:

                        state=c.state.waiting.reason


                    elif c.state.terminated:

                        state=c.state.terminated.reason



                result.append({


                    "name":pod.metadata.name,


                    "phase":pod.status.phase,


                    "container_status":state,


                    "node":pod.spec.node_name


                })



            return {


                "status":"success",

                "pods":result

            }




        except Exception as e:


            return {


                "status":"failed",

                "message":str(e)

            }





    # =====================================================
    # Logs
    # =====================================================
        # =====================================================
    # Services
    # =====================================================

    def get_services(self):

        try:

            services = self.core.list_namespaced_service(
                "default"
            )

            result = []


            for service in services.items:


                ports = []


                if service.spec.ports:

                    for port in service.spec.ports:

                        ports.append({

                            "port": port.port,

                            "target_port": port.target_port,

                            "node_port": port.node_port

                        })



                result.append({

                    "name": service.metadata.name,

                    "type": service.spec.type,

                    "cluster_ip": service.spec.cluster_ip,

                    "ports": ports

                })



            return {

                "status":"success",

                "services":result

            }



        except Exception as e:


            return {

                "status":"failed",

                "message":str(e)

            }

    def get_pod_logs(self,pod_name):


        try:


            logs=self.core.read_namespaced_pod_log(

                pod_name,

                "default"

            )


            return {


                "status":"success",

                "logs":logs

            }



        except Exception as e:


            return {


                "status":"failed",

                "message":str(e)

            }