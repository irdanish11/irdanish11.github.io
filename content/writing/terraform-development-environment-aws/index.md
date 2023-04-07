---
title: "DevOps: 1 - Setting up a Terraform Development Environment for AWS"
description: "Creating the S3 bucket and DynamoDB table that hold Terraform's remote state and locks on AWS, plus a sample ECR repository, a Route 53 zone and outputs, then running init, plan and apply."
date: 2023-04-07
tags: ["terraform-cloud", "terraform", "terraform-state", "aws", "terraform-setup"]
ShowToc: false
cover:
  image: "cover.webp"
  alt: "HashiCorp Terraform and AWS logos"
  caption: "Terraform IaC on AWS"
  relative: true
---

*Originally published in [Towards AWS](https://towardsaws.com/devops-1-setting-up-a-terraform-development-environment-for-aws-5134274dde5a) on Medium on 7 April 2023.*

Terraform is a popular open-source tool for provisioning and managing cloud infrastructure. If you’re new to Terraform, the first step is to set up a development environment. In this tutorial, we’ll walk through the process of creating the infrastructure required to manage the Terraform state on AWS backend and not only that we will also create some other prerequisite infrastructure that would help us in the future when we are provisioning new infrastructure.

The other pieces of infrastructure that we will create include a *Hello World* ECR repository that we can use as a first image whenever we are provisioning an Image Lambda Function and the second piece is a Route53 Hosted Zone which we will use as a default DNS zone whenever we provision a new Route53 record.

All of the code for this article can be found on my [GitHub](https://github.com/irdanish11) [Terraform Repository](https://github.com/irdanish11/terraform-iac/tree/main/aws/infrastructure/01-terraform-prerequisite-configurations)

## Prerequisites:

Before getting started, you’ll need to have the following:

- An AWS account
- AWS CLI installed and AWS Access Key Configured
- Terraform installed

## Infrastructure for Terraform Backend State Management

Terraform state is the representation of the resources created by Terraform, including their properties, dependencies, and other metadata. This state is used by Terraform to plan and apply changes to the infrastructure. To manage Terraform state for AWS, we need to consider several factors. In this article, we’ll explore the best practices for managing Terraform state in AWS, including creating an S3 bucket and DynamoDB table, configuring the backend, and managing state changes.

While each can be used independently, using both services together provides additional benefits, such as enhanced security and data consistency. By encrypting the S3 bucket and enabling versioning, you can ensure the security of the Terraform state information, while also being able to track and manage changes over time. By using DynamoDB to store metadata, you can ensure that Terraform always has access to the latest state information, even if a specific version of the S3 object is not available.

In this tutorial we will be using following [Terraform AWS modules](https://registry.terraform.io/namespaces/terraform-aws-modules) from [Anton Babenko](https://github.com/antonbabenko) to create our required infrastructure.

- [S3 Bucket Module](https://registry.terraform.io/modules/terraform-aws-modules/s3-bucket/aws/latest)
- [DynamoDB Module](https://registry.terraform.io/modules/terraform-aws-modules/dynamodb-table/aws/latest)
- [ECR Module](https://registry.terraform.io/modules/terraform-aws-modules/ecr/aws/latest)
- [Route53 Module](https://registry.terraform.io/modules/terraform-aws-modules/route53/aws/latest)
- [Null Label Module](https://registry.terraform.io/modules/cloudposse/label/null/latest)

### 1. Setting up Terraform variables for required infrastructure

First we will setup the variables.tf file which will contain all the variable definitions.

```hcl
variable "project" {
  type = string
}

variable "environment" {
  type = string
}

variable "region" {
  type = string
}

variable "profile" {
  type = string
}

variable "domain_name" {
  type = string
}
```

Then we will create terraform.tfvars file that contains the values for the variables used in the Terraform configuration.

```hcl
##Variables
region      = "us-east-1"
project     = "infrafy"
environment = "dev" 
domain_name = "infrafy.codetronix.xyz" #Format => <project>.<company-name>.<domain-extensions>
profile     = "aws-access-key-profile-name" # 
```

Here the variable project can be considered as a product of a your company codetronix . Change the above values accordingly for your use case.

Then setup the provider in main.tf file:

```hcl
provider "aws" {
  region = "us-east-1"
  profile = "aws-access-key-profile-name"
}
```

### 2. Create an S3 Bucket

First, we’ll create an S3 bucket to store the Terraform state file. In the following code block first we are creating a null label for our S3 bucket (i.e. name for our S3 bucket) and then we use terraform-aws-s3 module to create the S3 bucket, in the we will block all public access and deny all the access to the bucket without HTTPS and also enable the versioning for the bucket.

```hcl
## Label for S3 bucket for backend
module "s3-label" {
  source = "../../modules/terraform-null-label"

  namespace   = var.project
  environment = var.environment
  name        = "backend-tfstate"

  label_order = ["namespace", "name", "environment"]

  additional_tag_map = {
    ManagedBy = "Terraform"
  }
}

## S3 bucket for backend
module "s3_bucket" {
  source = "../../modules/terraform-aws-s3"

  bucket                                = module.s3-label.id
  acl                                   = "private"
  attach_deny_insecure_transport_policy = true
  block_public_acls                     = true
  block_public_policy                   = true
  ignore_public_acls                    = true
  restrict_public_buckets               = true

  versioning = {
    enabled = true
  }

}
```

### 3. Create a DynamoDB Table

Next, we’ll create a DynamoDB table to store the locking information. The DynamoDB table used for Terraform state is designed to store the state information in a structured format that can be easily queried and updated. Each row in the table represents a resource managed by Terraform, and the columns store information about the resource, including its configuration and dependencies.

One of the benefits of using DynamoDB as a backend is that it provides built-in support for high availability and durability. DynamoDB automatically replicates data across multiple availability zones, ensuring that the state information is always available even in the event of a regional outage.

```hcl
## Label for dynamodb table for backend
module "dynamodb-label" {
  source = "../../modules/terraform-null-label"

  namespace   = var.project
  environment = var.environment
  name        = "tfstate-lock"

  label_order = ["namespace", "name", "environment"]

  additional_tag_map = {
    ManagedBy = "Terraform"
  }
}

## dynamodb table for backend
module "dynamodb_table" {
  source = "../../modules/terraform-aws-dynamodb-table"

  name     = module.dynamodb-label.id
  hash_key = "LockID"

  attributes = [
    {
      name = "LockID"
      type = "S"
    }
  ]
}
```

In the above code block first we have created the null label for DynamoDB table and then we have created the DynamoDB table.

With that it completes the infrastructure required to store the Terraform state in the backend.

## Other pieces of Infrastructure (optional):

The other two pieces that we are going to work on are totally optional.

### 1. Setting Hello World ECR Repository:

Now we are going to create an ECR repository that will serve us as a go to image for our Image Lambda Functions. In order to do that make sure you have Docker installed on your machine.

First we will create the ECR Repository;

```hcl
## Sample hello world ECR repository
module "ecr" {
  source = "../../modules/terraform-aws-ecr"

  name                    = "sample-hello-world"
  scan_images_on_push     = false
  enable_lifecycle_policy = true
  max_image_count         = "1"
  image_tag_mutability    = "MUTABLE"

  tags = {
    Project     = var.project
    Environment = var.environment
  }
}
```

Then we will create a Dockerfile in the same directory as these terraform manifests with the following contents:

```dockerfile
FROM hello-world
CMD ["echo", "hello world"]
```

Finally we will call the terraform module that will build and upload the Docker Image to our ECR Repository:

```hcl
## Data source to get current account id
data "aws_caller_identity" "current" {}

## Sample hello world image to ECR
module "ecr_image" {
  source             = "../../modules/terraform-aws-ecr-image"
  dockerfile_dir     = "./"
  ecr_repository_url = module.ecr.repository_url
  region             = var.region
  profile            = var.profile
  account_id         = data.aws_caller_identity.current.account_id
}
```

### 2. Route53 Zone

The final piece of infrastruture that we are going to create is a hosted Route53 zone to use it as a default DNS zone whenever we provision a new Route53 record. Hosted zone is a container for DNS records for a specific domain. When you create a hosted zone in Route 53, you are creating a container that holds information about the domain name and its associated DNS records.

```hcl
module "zones" {
  source = "../../modules/terraform-aws-route53/zones"

  zones = {
    "main-domain" = {
      domain_name = "${var.domain_name}"
    }
  }
}
```

### 3. Outputs File

In the final step we will create the outputs.tf file for the infrastructure that we have created. In Terraform, the outputs.tffile is a file that defines the output values that are generated by your infrastructure. These output values can be used by other parts of your infrastructure or by external systems.

```hcl
 output "s3_bucket_id" {
  value = module.s3_bucket.s3_bucket_id
}

output "dynamodb_table_id" {
  value = module.dynamodb_table.dynamodb_table_id
}

output "repository_url" {
  value = module.ecr.repository_url
}

output "repository_arn" {
  value = module.ecr.repository_arn
}

output "ecr_image_url" {
  value = module.ecr_image.ecr_image_url
}

output "route53_zone_name_servers" {
  value = module.zones.route53_zone_name_servers
}
```

With that we complete our infrastructure and now its time to apply these terraform manifests.

## Apply the Terraform manifests:

Now we will provision the infrastructure that using the terraform manifests file that we have created.

First we initialize the terraform manifests directory which will download the necessary provider plugins and sets up the backend configuration for storing the state.

```bash
terraform init
```

Then we will validate the syntax and format of the Terraform configuration files. It checks for any errors or warnings in your code.

```bash
terraform validate
```

In the third step we will do the plan which will create an execution plan that shows what Terraform will do when you apply your configuration. It shows the resources that will be created, modified or destroyed.

```bash
terraform plan -var-file=./terraform.tfvars
```

Then finally after checking and verifying the execution plan we will apply the changes defined.

```bash
terraform apply -var-file=./terraform.tfvars
```

With this final step we have completed this tutorial and now we are ready to use our newly created infrastructure as our terrform state backend. In the next article we will look how we can use this terraform state backend to create the and store the our infrastructure state.

## Conclusion:

In conclusion, setting up a development environment for Terraform on AWS requires careful consideration of the infrastructure required to manage the Terraform state, including an S3 bucket and DynamoDB table. Additionally, creating a Route53 hosted zone and an ECR repository can further enhance your infrastructure provisioning workflow. By using the best practices outlined in this article, you can improve your efficiency and maintainability when working with Terraform on AWS.

As always, it’s important to regularly review and update your infrastructure code to ensure it remains in sync with your evolving infrastructure requirements. With the powerful features of Terraform and AWS, you can create a flexible and scalable infrastructure that can be easily managed and updated over time.

## Final Note

If you enjoyed this article and found it useful, be sure to follow me on [Medium](https://irdanish.medium.com/) and [GitHub](https://github.com/irdanish11) for more content like this. On Medium, you can find more articles on Cloud Computing, DevOps, Machine Learning and other related topics. On GitHub, you can find my open-source projects and code samples. By following me on these platforms, you can stay up-to-date with my latest work and learn more about best practices for managing infrastructure with Terraform and other cloud tools. Thanks for reading!
