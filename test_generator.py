from app.generators.yaml_generator import YAMLGenerator



generator = YAMLGenerator()


result = generator.generate_manifest(

    app_name="demo",

    image="nginx",

    replicas=2,

    container_port=80,

    service_port=80

)


print(result)