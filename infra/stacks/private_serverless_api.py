from constructs import Construct

from infra.stacks.base import KataStack
from aws_cdk import(
     aws_ec2 as ec2,
aws_apigateway as api_gateway,
     CfnParameter
    )



class PrivateServerlessAPIKataStack(KataStack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, wait_duration=6, **kwargs)

        VPC_CIDR: str = "10.0.0.0/16"
        VPC_NAME: str = "private-vpc"
        API_GATEWAY_NAME: str = 'private-api-gateway'
        
        subnet_configurations: list[ec2.SubnetConfiguration] = [
            ec2.SubnetConfiguration(
                name="private_subnet_config_1",
                subnet_type=ec2.SubnetType.PRIVATE_ISOLATED,
                cidr_mask=20,
            ),
            ec2.SubnetConfiguration(
                name="private_subnet_config_2",
                subnet_type=ec2.SubnetType.PRIVATE_ISOLATED,
                cidr_mask=20,
            ),
        ]
        project_vpc = ec2.Vpc(
            self,
            VPC_NAME,
            ip_addresses=ec2.IpAddresses.cidr(VPC_CIDR),
            subnet_configuration=subnet_configurations,
            max_azs=2,
        )

        # private api gateway
        """
        aws apigateway create-rest-api --name 'my-private-api' --endpoint-configuration '{"ipAddressType":"dualstack","types":["PRIVATE"],"vpcEndpointIds":[]}' 
        """
        
        # private_api_gateway = api_gateway.RestApi(self, id=API_GATEWAY_NAME, endpoint_configuration=)



