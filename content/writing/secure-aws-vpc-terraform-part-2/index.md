---
title: "Building a Secure AWS VPC with Terraform: Subnets, Internet Gateways, and More — Part-II"
description: "Provisioning the VPC from Part I with Terraform: the VPC itself, an internet gateway, public and private subnets with their route tables, and a NAT gateway with an Elastic IP."
date: 2023-05-02
tags: ["aws-vpc", "terraform", "aws", "vpc", "infrastructure-as-code"]
ShowToc: false
cover:
  image: "cover.webp"
  alt: "AWS VPC diagram: an internet gateway, public and private subnets across three availability zones, and a NAT gateway in one public subnet"
  caption: "Image From Author"
  relative: true
---

*Originally published in [Towards AWS](https://towardsaws.com/building-a-secure-aws-vpc-with-terraform-subnets-inetnet-gateways-and-more-part-ii-14369aac292) on Medium on 2 May 2023.*

In our previous article [AWS VPC (Virtual Private Cloud) — Part-I]({{< relref "/writing/aws-vpc-virtual-private-cloud-part-1" >}}), we delved into the basics of AWS VPC (Virtual Private Cloud), exploring concepts like subnets, route tables, internet and NAT gateways, and how they come together to form a VPC. In this article, we’ll dive into provisioning a secure and fully functional VPC, complete with all the necessary components. So, let’s jump right in!

![Source: giphy.com](fig-02.webp)

*Source: giphy.com*

All of the code for this article can be found on my [GitHub](https://github.com/irdanish11) [Terraform Repository](https://github.com/irdanish11/terraform-iac/tree/main/aws/infrastructure/02-vpc)

## Prerequisites:

To start working with Terraform and AWS, we need to set up the provider and backend configuration. In our previous article, [Setting up a Terraform Development Environment for AWS]({{< relref "/writing/terraform-development-environment-aws" >}}), we created an S3 Bucket and a DynamoDB table to manage our Terraform state. If you haven’t read that article yet, we recommend checking it out. Once we have the backend configured, we can write our provider block in the providers.tf file.

```hcl
terraform {
  required_providers {
    aws = {
      source = "hashicorp/aws"
      version = "4.62.0"
    }
  }
}

provider "aws" {
  # Configuration options
  region = "eu-west-2"
  profile = "aws-access-key-profile"
}

# Configuring S3 and DynamoDB backend for Terraform state
# terraform init -reconfigure
terraform {
  backend "s3" {
    bucket = "infrafy-backend-tfstate-bucket-dev"
    key    = "terraform.tfstate"
    region = "eu-west-2"
    profile = "aws-access-key-profile"
    dynamodb_table = "infrafy-tfstate-lock-dev"
  }    
}
```

In the Terraform manifest above, we begin by setting our cloud provider to ***AWS*** and specifying its version. Next, we configure the default region that will be used for infrastructure provisioning, as well as the AWS Access Keys profile. Finally, we configure our ***S3*** and ***DynamoDB*** as the backend to store and manage the Terraform state.

## Infrastructure for VPC:

Now we can summarize the infrastructure that we are going to create.

- VPC
- Intenet Gateway
- NAT Gateway
- 3 Public Subnets in three different Availability Zones
- 3 Private Subnets in three different Availability Zones
- Separate Route Tables for each of the 3 public and private subnets (Total 6 Route Tables).

By creating separate route tables for each of our subnets, we gain more control and flexibility in managing traffic for each subnet individually. Although we could create two route tables and associate them with all three public and private subnets respectively, having a dedicated route table for each subnet allows for more fine-grained management of network traffic.

### Variables:

Here we will create variables that are required for the provisioning of the VPC infrastructure.

- variables.tf

```hcl
## VPC variables
variable "vpc-cidr-block" {
  type = string
}

variable "public-subnets-cidr-blocks" {
    type = list(string)
}

variable "private-subnets-cidr-blocks" {
    type = list(string)
}

variable "public-subnet-1-cidr-block" {
  type = string
}

variable "public-subnet-2-cidr-block" {
  type = string
}

variable "public-subnet-3-cidr-block" {
  type = string
}

variable "private-subnet-1-cidr-block" {
  type = string
}

variable "private-subnet-2-cidr-block" {
  type = string
}

variable "private-subnet-3-cidr-block" {
  type = string
}
```

- terraform.tfvars

```hcl
## VPC variables
vpc-cidr-block = "10.20.0.0/16"
public-subnets-cidr-blocks = ["10.20.0.0/24", "10.20.1.0/24", "10.20.2.0/24"]
private-subnets-cidr-blocks = ["10.20.3.0/24", "10.20.4.0/24", "10.20.5.0/24"]

public-subnet-1-cidr-block = "10.20.0.0/24"
public-subnet-2-cidr-block = "10.20.1.0/24"
public-subnet-3-cidr-block = "10.20.2.0/24" 

private-subnet-1-cidr-block = "10.20.3.0/24"
private-subnet-2-cidr-block = "10.20.4.0/24"
private-subnet-3-cidr-block = "10.20.5.0/24"
```

First we have CIDR Block for VPC which is 10.20.0.0/16 , that means that we can have 65,531 IP address in our VPC.

> exponent = 32–16 = 16

> Number of IPs In VPC = 2¹⁶ — 5 = 65,531 IP Addresses

Each subnet is having a CIDR Block with the range of 8 bits (32–24=8), meaning each subnet can have total 251 IP addresses (5 IP addresses are reserved in each CIDR Block). For more information please visit [AWS Documentation](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html).

### VPC:

In the vpc.tf file, we can find all the necessary resources for creating a VPC. Let's begin by writing the null label and VPC resource block, we will set theinstance_tenancy to default in VPC resource block. This attribute determines whether EC2 instances launched in the VPC use the tenancy attribute specified at instance launch or use a dedicated tenancy, which incurs an additional per-region fee of $2 per hour, plus an hourly per-instance usage fee. While using dedicated instance_tenancy offers more security and may be necessary for compliance, default instance_tenancy is typically sufficient for most use cases.

```hcl
## Null label for VPC 
module "label-kodetronix-vpc" {
  source = "../../modules/terraform-null-label"

  namespace   = var.project
  environment = var.environment
  name        = "vpc"

  label_order = ["namespace", "name", "environment"]

  additional_tag_map = {
    ManagedBy = "Terraform"
  }
}

## VPC
resource "aws_vpc" "kodetronix-vpc" {
  cidr_block           = var.vpc-cidr-block
  instance_tenancy = "default"
  tags = {
    Name = "${module.label-kodetronix-vpc.id}"
  }
}
```

### Internet Gateway:

Now we will write resource blocks for Internet Gateway:

```hcl
## VPC Internet Gateway
resource "aws_internet_gateway" "vpc-igw" {
  vpc_id = aws_vpc.kodetronix-vpc.id
  tags = {
    Name = "${var.project}-IGW"
  }
}
```

Here we have created a resource block for AWS Internet Gateway and provided the VPC ID with which IGW will be associated and tags for the name of the IGW resource.

### Public Subnets:

In the next step of our VPC provisioning using Terraform, we will define resource blocks for our public subnets in three availability zones: a, b and c. We will also create three route tables for these subnets and add a route to the Internet Gateway, which will allow us to make the subnets public. This will ensure that our resources in these subnets can communicate with the internet, enabling us to host public-facing services.

```hcl
############# Public Subnet 1 #############
## Public Subnet 1
resource "aws_subnet" "vpc-public-subnet-1" {
  vpc_id = aws_vpc.kodetronix-vpc.id
  cidr_block = var.public-subnet-1-cidr-block
  availability_zone = "${var.region}a"
  tags = {
    Name = "${var.project}-public-subnet-01"
  }
}

## Route Table for Public Subnet 1
resource "aws_route_table" "public-subnet-1-rtb" {
  vpc_id = aws_vpc.kodetronix-vpc.id
    route {
        cidr_block = "0.0.0.0/0"
        gateway_id = aws_internet_gateway.vpc-igw.id
    }
  tags = {
    Name = "${var.project}-rtb-public-subnet-01"
  }
}

## Route Table Association for Public Subnet 1
resource "aws_route_table_association" "public-subnet-1-rtb-association" {
  subnet_id = aws_subnet.vpc-public-subnet-1.id
  route_table_id = aws_route_table.public-subnet-1-rtb.id
}
```

In the above code snippet, we begin by creating a resource block for the subnet, where we set the VPC ID and CIDR block variable for the subnet and designate it to availability zone a. Following this, we create a resource block for the route table and add a route to the public internet 0.0.0.0/0 along with the Internet Gateway ID. This ensures that all traffic meant for the public internet is routed through the Internet Gateway. Lastly, we create a resource block for the route table association to attach the previously created route table to the subnet.

In order to keep this article concise, the code for the remaining two public subnets has not been provided. However, you can access the complete code for this article by visiting my [Terraform GitHub Repository](https://github.com/irdanish11/terraform-iac/tree/main/aws/infrastructure/02-vpc).

### NAT Gateway:```hcl
## Elastic IP for NAT Gateway
resource "aws_eip" "nat-gateway-eip" {
  vpc = true
  tags = {
    Name = "${var.project}-nat-gateway-eip"
  }
}
  
## VPC NAT(Network Address Translation) Gateway
resource "aws_nat_gateway" "vpc-nat-gateway" {
  allocation_id = aws_eip.nat-gateway-eip.id
  subnet_id = aws_subnet.vpc-public-subnet-1.id
  tags = {
    Name = "${var.project}-nat-gateway"
  }
}
```

The first resource block is for AWS Elastic IP, Elastic IP addresses are required for NAT Gateways in AWS as they provide a fixed public IP address that can be associated with a NAT Gateway even after it’s replaced. NAT Gateways provide internet access to resources within private subnets of a VPC, and they need to have a fixed public IP address that remains unchanged even after the gateway is replaced, as any change in the public IP address would disrupt the connections of resources using the NAT Gateway. Elastic IP addresses allow for this fixed public IP address assignment, making NAT Gateways more reliable and easier to manage.

After creating Elastic IP for NAT Gateway we write NAT Gateway Resource Block, as it required the NAT Gateway has to be created in one of the public subnets, so we provide the subnet ID of public subnet 1 and also provide the Elastic IP ID. While we’re only creating one NAT Gateway in this example, for high availability, it’s recommended to create three separate NAT Gateways, one in each of the public subnets. This ensures that even if one availability zone goes down, traffic from the private subnets can still reach the internet.

### Private Subnets:

In the final step of our VPC provisioning, we will create private subnets to isolate resources from the public internet. Creating private subnets involves creating the same three resource blocks as we did for public subnets: subnet, route table, and route table association. However, the main difference is that private subnets do not have a route to the public internet. Instead, they have a route to the NAT Gateway. In the route table for private subnets, we add a route that routes all traffic outside of the VPC range to the NAT Gateway. This ensures that private resources can access the internet through the NAT Gateway, but the internet cannot directly access the private resources.

```hcl
############# Private Subnet 1 #############
## Private Subnet 1
resource "aws_subnet" "vpc-private-subnet-1" {
  vpc_id = aws_vpc.kodetronix-vpc.id
  cidr_block = var.private-subnet-1-cidr-block
  availability_zone = "${var.region}a"
  tags = {
    Name = "${var.project}-private-subnet-01"
  }
}

## Route Table for Private Subnet 1
resource "aws_route_table" "private-subnet-1-rtb" {
  vpc_id = aws_vpc.kodetronix-vpc.id
  route {
    cidr_block = "0.0.0.0/0"
    nat_gateway_id = aws_nat_gateway.vpc-nat-gateway.id
  }
  tags = {
    Name = "${var.project}-rtb-private-subnet-01"
  }
}

## Route Table Association for Private Subnet 1
resource "aws_route_table_association" "private-subnet-1-rtb-association" {
  subnet_id = aws_subnet.vpc-private-subnet-1.id
  route_table_id = aws_route_table.private-subnet-1-rtb.id
}
```

We have not included the creation of Security Groups and NACLs in this article as we plan to cover them in our upcoming articles where we will also discuss the different solution architectures and there will be an appropriate need for Security Groups and NACLs in those solutions.

In our upcoming article titled [*Creating a Bastion Host for Secure Access to Your AWS Infrastructure with Terraform*]({{< relref "/writing/bastion-host-aws-terraform" >}}), we will demonstrate how to provision an EC2 instance as a Bastion Host. This Bastion Host will act as a secure and controlled entry point for users to access resources in the private network.

## Final Note

If you enjoyed this article and found it useful, be sure to follow me on [Medium](https://irdanish.medium.com/) and [GitHub](https://github.com/irdanish11) for more content like this. On Medium, you can find more articles on Cloud Computing, DevOps, Machine Learning and other related topics. On GitHub, you can find my open-source projects and code samples. By following me on these platforms, you can stay up-to-date with my latest work and learn more about best practices for managing infrastructure with Terraform and other cloud tools. Thanks for reading!
