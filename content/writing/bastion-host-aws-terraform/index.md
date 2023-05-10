---
title: "Creating a Bastion Host for Secure Access to Your AWS Infrastructure with Terraform"
description: "Why a bastion host lets you reach private subnets without exposing them, and how to provision one with Terraform: an SSH key pair, a security group, an Elastic IP and the EC2 instance."
date: 2023-05-10
tags: ["terraform", "bastion-host", "ec2", "iac", "aws"]
ShowToc: false
cover:
  image: "cover.webp"
  alt: "AWS architecture diagram: a VPC across two availability zones, with a NAT gateway and an EC2 bastion host in the public subnets and application services in the private subnets"
  caption: "Photo by Author Irfan Danish"
  relative: true
---

*Originally published in [Towards AWS](https://towardsaws.com/creating-a-bastion-host-for-secure-access-to-your-aws-infrastructure-with-terraform-17ee287bb3d) on Medium on 10 May 2023.*

In my previous article [Building a Secure AWS VPC with Terraform: Subnets, Internet Gateways, and More — Part-I]({{< relref "/writing/aws-vpc-virtual-private-cloud-part-1" >}}) and [Part-II]({{< relref "/writing/secure-aws-vpc-terraform-part-2" >}}) , we explored the process of provisioning a secure Virtual Private Cloud (VPC) infrastructure on AWS. We discussed various components like subnets, security groups, and network ACLs to ensure a robust and protected environment. Building upon that foundation, today we will delve into the concept of an EC2 bastion host.

In today’s interconnected world, ensuring the security of our cloud infrastructure is paramount. As organizations increasingly adopt cloud technologies, it becomes crucial to implement robust security measures to safeguard sensitive data and systems. One such security measure is the use of an ***bastion host*** — an essential component of a secure infrastructure setup. In this article, we will explore the concept of an EC2 bastion host, its significance, the benefits it offers in enhancing security within your AWS environment and walk through the step-by-step process of setting it up. So, if you’re ready to strengthen the security of your infrastructure and manage your resources more effectively, let’s dive into the world of EC2 bastion hosts.

## Demystifying the Bastion Host:

A bastion host, also known as a jump box or a jump server, acts as a fortified gateway between external networks (e.g., the internet) and internal private networks (private subnets). While this isolation adds an extra layer of security, it can pose challenges when administrators or developers require remote access for maintenance, debugging, or troubleshooting purposes. This is where a bastion host comes into play, it serves as a secure and controlled access point, allowing authorized users to connect to resources within the private network from remote locations. By acting as a single entry point, the bastion host minimizes the exposure of your internal network, reducing the attack surface and strengthening the overall security posture.

## Benefits of Using an EC2 Bastion Host:

1. ***Enhanced Security:*** The bastion host acts as a gatekeeper, granting access to specific users or IP addresses while enforcing strong authentication and secure protocols. It helps protect your private instances from direct exposure to the internet, reducing the risk of unauthorized access and potential security breaches.
2. ***Centralized Access Control:*** With an EC2 bastion host in place, you can enforce fine-grained access control policies, limiting the number of users who have direct access to the private instances. This centralized approach ensures better governance and auditing capabilities, making it easier to track and monitor access to critical resources.
3. ***Simplified Networking:*** By utilizing an EC2 bastion host, you can streamline your network architecture. Rather than exposing multiple instances to the public internet, you consolidate remote access through a single entry point, reducing the complexity of managing and securing multiple access points.
4. ***Monitoring and Auditing:*** An EC2 bastion host provides a centralized location to collect logs, monitor user activity, and track SSH sessions. This facilitates better visibility into who is accessing your resources and enables auditing capabilities to meet compliance requirements.

## Provisioning EC2 Bastion Host using Terraform

To continue our journey towards building a secure and well-managed AWS infrastructure using Terraform, we will now focus on provisioning an EC2 bastion host. As a prerequisite, we will be utilizing the VPC infrastructure that we have set up in our previous article, [Building a Secure AWS VPC with Terraform: Subnets, Internet Gateways, and More — Part II]({{< relref "/writing/secure-aws-vpc-terraform-part-2" >}}). In case you missed it, we highly recommend giving it a read as it lays the groundwork for the bastion host setup.

All of the code for this article can be found on my [GitHub](https://github.com/irdanish11) [Terraform Repository](https://github.com/irdanish11/terraform-iac/tree/main/aws/infrastructure/03-ec2-bastion-host)

### Variables for EC2 Bastion Host

1. variables.tf file.

```hcl
# EC2 Bastion Host variables
variable "ec2-bastion-public-key-path" {
  type = string
}

variable "ec2-bastion-private-key-path" {
  type = string
}

variable "ec2-bastion-ingress-ip-1" {
  type = string
}
```

2. terraform.tfvars file.

```hcl
## EC2 Bastion Host Variables
ec2-bastion-public-key-path = "../secrets/ec2-bastion-key-pair.pub"
ec2-bastion-private-key-path = "../secrets/ec2-bastion-key-pair.pem"
ec2-bastion-ingress-ip-1 = "0.0.0.0/0"
```

![Photo by Markus Spiske on Unsplash](fig-02.webp)

*Photo by [Markus Spiske](https://unsplash.com/@markusspiske?utm_source=medium&utm_medium=referral) on [Unsplash](https://unsplash.com?utm_source=medium&utm_medium=referral)*

**Caution!** In the terraform.tfvars file we have temporarily setup the value of ec2-bastion-ingress-ip-1 (incoming traffic range) to 0.0.0.0/0 for demonstration purposes. This configuration allows unrestricted access to the EC2 bastion host from the public internet using your SSH key. However, it’s important to note that this approach is highly insecure. In a real-world scenario, it is strongly recommended to restrict incoming traffic only to trusted sources, such as your organization’s VPN or the CIDR range of your organization’s network. By implementing these restrictions, you ensure a much higher level of security for your EC2 bastion host and protect it from unauthorized access.

### Generating SSH Key Pair:

Our next step is to generate SSH Key pair for our EC2 Bastion host and create AWS SSH Key Pair resource as well. There are two ways you can create and manage SSH Key Pair for EC2 Bastion Host, we demonstrate both:

- Using Terraform tls_private_key resource:

```hcl
## Generate PEM (and OpenSSH) formatted private key.
resource "tls_private_key" "ec2-bastion-host-key-pair" {
  algorithm = "RSA"
  rsa_bits = 4096
}

## Create the file for Public Key
resource "local_file" "ec2-bastion-host-public-key" {
  depends_on = [ tls_private_key.ec2-bastion-host-key-pair ]
  content = tls_private_key.ec2-bastion-host-key-pair.public_key_openssh
  filename = var.ec2-bastion-public-key-path
}

## Create the sensitive file for Private Key
resource "local_sensitive_file" "ec2-bastion-host-private-key" {
  depends_on = [ tls_private_key.ec2-bastion-host-key-pair ]
  content = tls_private_key.ec2-bastion-host-key-pair.private_key_pem
  filename = var.ec2-bastion-private-key-path
  file_permission = "0600"
}

## AWS SSH Key Pair
resource "aws_key_pair" "ec2-bastion-host-key-pair" {
  depends_on = [ local_file.ec2-bastion-host-public-key ]
  key_name = "${var.project}-ec2-bastion-host-key-pair-${var.environment}"
  public_key = tls_private_key.ec2-bastion-host-key-pair.public_key_openssh
}
```

Terraform provides the tls_private_key resource, which allows you to generate an SSH key pair within your Terraform configuration. This option is convenient if you prefer managing the key generation process directly in your Terraform code. You can define the key pair parameters, such as the algorithm, length, and format, within the resource block.

You can see from above code snippet we are using tls_private_key resource to generate the SSH private and public keys, and then we use local_file and local_sensitive_file resources to store and manage the generated private key securely. The local_file resource allows you to save the private key to a local file on your machine, which can be useful for accessing it outside of Terraform. However, since the private key contains sensitive information, such as authentication credentials, it's crucial to protect it. Here, the local_sensitive_file resource comes into play by encrypting the private key and storing it securely.

By using both local_file and local_sensitive_file resources, you can ensure that the private key is safely stored and easily accessible when needed, striking a balance between convenience and security in managing your SSH key pair.

- Using ssh-keygen:

First we need to create the SSH Key Pair using following command:

```bash
ssh-keygen -t rsa -C "you.email@example.com" -b 4096
```

It will prompt you to enter the complete path to the file in which to save the key enter the path e.g path-to-repo/terraform-iac/aws/infrastructure/secrets/ec2-bastion-key-pair. Then it will ask for password enter a secure password for key. Then change the permissions of the SSH private key so that only your user can access the key by running the following command:

```bash
chmod 600 path-to-repo/terraform-iac/aws/infrastructure/secrets/ec2-bastion-key-pair
```

Once the SSH Key Pair is generated we will write our AWS Key Pair resource as follows:

```hcl
## AWS SSH Key Pair
resource "aws_key_pair" "ec2-bastion-host-key-pair" {
  key_name = "${var.project}-ec2-bastion-host-key-pair-${var.environment}"
  public_key = file(var.ec2-bastion-public-key-path)
}
```

### Networking (Security Group & Elastic IP):

Now we will create a Security Group to control the inbound and outbound traffic for EC2 bastion host instance:

```hcl
resource "aws_security_group" "ec2-bastion-sg" {
  description = "EC2 Bastion Host Security Group"
  name = "${var.project}-ec2-bastion-sg-${var.environment}"
  vpc_id = aws_vpc.kodetronix-vpc.id
  ingress {
    from_port = 22
    to_port = 22
    protocol = "tcp"
    cidr_blocks = [var.ec2-bastion-ingress-ip-1]
    description = "Open to Public Internet"
  }
  egress {
    from_port = 0
    to_port = 0
    protocol = "-1"
    ipv6_cidr_blocks = ["::/0"]
    description = "IPv6 route Open to Public Internet"
  }
  egress {
    from_port = 0
    to_port = 0
    protocol = "-1"
    cidr_blocks = ["0.0.0.0/0"]
    description = "IPv4 route Open to Public Internet"
  }
}
```

In the above terraform resource block we create a security group in our VPC (that we have created in our previous article). For ingress traffic, the security group allows TCP traffic on port 22 (SSH) from a specific IP address defined by the variable var.ec2-bastion-ingress-ip-1, you can also add multiple IP addresses as well. This configuration allows SSH access to the EC2 bastion host from the specified IP address, typically used for secure remote administration.

Regarding egress traffic, the security group allows all traffic (protocol “-1”) to be sent out to the public internet. This includes both IPv4 (cidr_blocks = ["0.0.0.0/0"]) and IPv6 (ipv6_cidr_blocks = ["::/0"]) traffic. These rules ensure that the EC2 bastion host can communicate with external resources if necessary.

Next we will create Elastic IP for our EC2 bastion host. Using an Elastic IP (EIP) for a bastion host offers several benefits and is considered a best practice in secure infrastructure design. By associating an EIP with the bastion host, you ensure that its public IP address remains consistent even if the instance is stopped, restarted or replaced. This provides stability for accessing the bastion host, as you can rely on a fixed IP address instead of having to constantly update your access rules or DNS records.

```hcl
## EC2 Bastion Host Elastic IP
resource "aws_eip" "ec2-bastion-host-eip" {
    vpc = true
    tags = {
    Name = "${var.project}-ec2-bastion-host-eip-${var.environment}"
    }
}
```

### EC2 Instance & Elastic IP Association:

Finally now we will create EC2 instance that we will be using as bastion host.

```hcl
resource "aws_instance" "ec2-bastion-host" {
    ami = "ami-0d76271a8a1525c1a"
    instance_type = "t2.micro"
    key_name = aws_key_pair.ec2-bastion-host-key-pair.key_name
    vpc_security_group_ids = [ aws_security_group.ec2-bastion-sg.id ]
    subnet_id = aws_subnet.vpc-public-subnet-2.id
    associate_public_ip_address = false
    user_data                   = file(var.bastion-bootstrap-script-path)
    root_block_device {
      volume_size = 8
      delete_on_termination = true
      volume_type = "gp2"
      encrypted = true
      tags = {
        Name = "${var.project}-ec2-bastion-host-root-volume-${var.environment}"
      }
    }
    credit_specification {
      cpu_credits = "standard"
    }
    tags = {
        Name = "${var.project}-ec2-bastion-host-${var.environment}"
    }
    lifecycle {
      ignore_changes = [ 
        associate_public_ip_address,
       ]
    }
}
```

The provided Terraform code snippet represents the definition of an AWS EC2 instance resource named “ec2-bastion-host” in the Terraform configuration. This resource is responsible for provisioning and managing an EC2 bastion host within the specified AWS environment.

The EC2 instance is created with the Amazon Linux Amazon Machine Image (AMI) using the ami attribute and has an instance type of t2.micro. The SSH key pair for authentication is specified with key_name using the aws_key_pair.ec2-bastion-host-key-pair.key_name reference that we have created earlier. The EC2 instance is launched in the specified public subnet 2, to ensure it resides in the desired network segment. The option associate_public_ip_address is set to false, indicating that the EC2 instance won't have a public IP address associated with it.

The configuration also defines the root block device attributes, including the volume size, deletion on termination, volume type, encryption, and associated tags. The credit_specification section sets the CPU credits to "standard" for the instance. Lastly, the lifecycle block is included to ignore changes in the associate_public_ip_address attribute during updates to prevent unnecessary modifications.

To access our EC2 bastion host now we are going to associate Elastic IP that we have created earlier with our EC2 instance using following terraform resource block:

```hcl
## EC2 Bastion Host Elastic IP Association
resource "aws_eip_association" "ec2-bastion-host-eip-association" {
    instance_id = aws_instance.ec2-bastion-host.id
    allocation_id = aws_eip.ec2-bastion-host-eip.id
}
```

Now we are ready to apply the infrastructure, once the infrastructure is provisioned you can use you private key and the public IP of your EIP to access the EC2 bastion host as follows:

```bash
ssh -i ec2-bastion-key-pair.pem ec2-user@<public-ipv4-of-eip>
```

## Conclusion:

In conclusion, an EC2 Bastion Host is an important component of a secure AWS architecture as it provides a secure and controlled way to access instances within a private subnet. Provisioning the EC2 Bastion Host using Terraform allows for easy management of infrastructure as code. In this article, we went through the process of provisioning an EC2 Bastion Host using Terraform and also highlighted the importance of using best practices, such as limiting incoming traffic and using an Elastic IP address. By following these best practices, we can ensure a secure and manageable infrastructure that is easy to maintain and scale as required. We hope this article has provided valuable insights into the EC2 Bastion Host and how to provision it using Terraform. With EC2 Bastion Host setup in our next article [RDS: Deploying Scalable and Resilient Relational Databases Using Terraform IaC]({{< relref "/writing/rds-terraform-scalable-resilient-databases" >}}) you can check how to deploy a relational database using AWS RDS.

### Recommended Readings:

- [DevOps: 1 — Setting up a Terraform Development Environment for AWS]({{< relref "/writing/terraform-development-environment-aws" >}})
- [Building a Secure AWS VPC with Terraform: Subnets, Internet Gateways, and More — Part-I]({{< relref "/writing/aws-vpc-virtual-private-cloud-part-1" >}})
- [Building a Secure AWS VPC with Terraform: Subnets, Internet Gateways, and More — Part-II]({{< relref "/writing/secure-aws-vpc-terraform-part-2" >}})
- [RDS: Deploying Scalable and Resilient Relational Databases Using Terraform IaC]({{< relref "/writing/rds-terraform-scalable-resilient-databases" >}})

## Final Note

If you enjoyed this article and found it useful, be sure to follow me on [Medium](https://irdanish.medium.com/) and [GitHub](https://github.com/irdanish11) for more content like this. On Medium, you can find more articles on Cloud Computing, DevOps, Machine Learning and other related topics. On GitHub, you can find my open-source projects and code samples. By following me on these platforms, you can stay up-to-date with my latest work and learn more about best practices for managing infrastructure with Terraform and other cloud tools. Thanks for reading!
