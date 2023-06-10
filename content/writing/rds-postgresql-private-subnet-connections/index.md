---
title: "Unlocking RDS PostgreSQL in a Private Subnet: Exploring Different Connection Approaches"
description: "Three ways to reach an RDS PostgreSQL database in a private subnet through a bastion host: an SSH tunnel from the terminal, the sshtunnel library in Python, and pgAdmin 4's built-in SSH tunnel."
date: 2023-06-10
tags: ["aws-rds", "ssh-tunnel", "postgres", "rds-connection", "rds"]
ShowToc: false
cover:
  image: "cover.webp"
  alt: "Diagram: RDS PostgreSQL in a private subnet and an EC2 bastion host in a public subnet, reached over an SSH tunnel from pgAdmin and Python"
  relative: true
---

*Originally published in [Towards AWS](https://towardsaws.com/unlocking-rds-postgresql-in-a-private-subnet-exploring-different-connection-approaches-7101cc52040f) on Medium on 10 June 2023.*

In my earlier years when I was starting my development career I really find it hard to connect to RDS Databases in private subnet to setup my local environment so I can run some SQL queries on the databases, as I didn’t find any proper guide. In this article we will look into different ways how we can connect to a RDS PostgreSQL database.

I assume that you have setup your SSH key for your bastion host, if you haven’t gone through my earlier articles I would recommend checking on we have created [EC2 Bastion Host]({{< relref "/writing/bastion-host-aws-terraform" >}}) and a [RDS PostgreSQL]({{< relref "/writing/rds-terraform-scalable-resilient-databases" >}}) using Terraform. In the article EC2 Bastion Host article we have created SSH Key pair to access bastion host, but that was generic key, if you want to create a user specific SSH key, you can follow the following steps:

Create SSH Key pair in your local system using following command:

```bash
ssh-keygen ~/.ssh/<key-name>
```

Then add the contents of the public key (file with .pub extension) to the authorized keys by copying and and pasting the contents in the following file on the EC2 Bastion host using following command:

```bash
vi ~/.ssh/authorized_keys

or 

nano ~/.ssh/authorized_keys
```

Now in order to connect to EC2 Bastion Host if your EC2 bastion host is restricted (not allowing access from anywhere on the internet), then in that case either add your IPv4 address Security Group of EC2 Bastion host or if you/your organization uses VPN to connect to AWS, then make sure that your are using that VPN to connect to the EC2 Bastion host.

From now on I will assume that infrastructure that we have provisioned in the previous articles. We have created EC2 Bastion host using Amazon Linux so our username for our bastion host will be ec2-user.

### Connecting from your Terminal:

In order to connect from your terminal we will use following command:

```bash
nohup ssh -i "<key-name>" -NL 8886:<postgres-rds-endpoint>:5432 \
ec2-user@<bastion-public-ipv4-address> &
```

In the above command we are using nohup to execute the command in the background and ensure it continues running even if the terminal session is closed. -NL 8886:\<postgres-rds-endpoint>:5432 sets up a local port forwarding. It binds the local port 8886 of EC2 Bastion host to the \<postgres-rds-endpoint> and port 5432 on the bastion host. This allows communication between the local machine and the PostgreSQL database running on the remote server.

By running this command, you create a tunnel through which you can securely access the PostgreSQL database hosted on the remote server using a local client on your machine. The local port 8886 is forwarded to the PostgreSQL service running on the remote server, enabling you to interact with the database as if it were running locally.

Now to check if the tunnel is established correctly or not we can use following command:

```bash
ps -ef | grep ssh

or

netstat -nta tcp | grep -i LISTEN | grep 8886
```

To test connection to RDS use following command and provide the password:

```bash
psql -h <rds-endpoint> -p 5432 -U <user-name> -d postgres
```

### Connecting from Python:

In order to connect from python we will be creating an SSH Tunnel using python, in order to connect to RDS PostgreSQL from python we need to have following dependencies installed on virtual environment:

```bash
pip install sshtunnel psycopg2-binary
```

We can also use psycopg2 instead of psycopg2-binary, but usually it requires to install some extra build dependencies because psycopg2 wheel is built from source during installation on case of simple psycopg2.

Once these packages are installed we connect to RDS PostgreSQL using following code:

```python
import psycopg2
from typing import Tuple
from sshtunnel import SSHTunnelForwarder

# Type Aliases
Connection = psycopg2.extensions.connection
TunnelConnection = Tuple[SSHTunnelForwarder, Connection]


def get_tunnel_db_connection(bastion_host_ip: str, bastion_user: str,
                             bastion_pkey: str, db_name: str, db_password: str,
                             db_user: str, rds_host: str) -> TunnelConnection:
    bastion_port = 22
    rds_port = 5432
    server = SSHTunnelForwarder(
        (bastion_host_ip, bastion_port),
        ssh_username=bastion_user,
        ssh_pkey=bastion_pkey,
        remote_bind_address=(rds_host, rds_port))
    server.start()
    connection = psycopg2.connect(
        host="127.0.0.1",
        port=server.local_bind_port,
        dbname=db_name,
        password=db_password,
        user=db_user
    )
    return server, connection


# creates the tunnel and connection to the database
tunnel, conn = get_tunnel_db_connection(
    bastion_host_ip="<public-ipv4-ec2-bastion-host>",
    bastion_user="ec2-user",
    bastion_pkey="path/to/key/ec2-bastion-key-pair.pem",
    db_name="postgres",
    db_password="<db-password>",
    db_user="infrafypostgres",
    rds_host="rds-endpoint"
)

# execute the query
cursor = conn.cursor()
cursor.execute('SELECT datname FROM pg_database')
result = cursor.fetchall()
print(f"Result: \n{result}")
# close the tunnel
tunnel.stop()
```

In the above code we are using sshtunnel library to create the tunnel and the psycopg2 library to interact with the database.

The get_tunnel_db_connection function sets up an SSH tunnel between the local machine and a bastion host, forwarding traffic to the specified PostgreSQL database. It then establishes a connection to the database using psycopg2, configuring it to use the local host and the port assigned to the tunnel. The function returns the SSH tunnel object and the database connection.

By calling the get_tunnel_db_connection function and providing the necessary parameters, you can establish a secure connection to the PostgreSQL database. The code then executes a query on the database, retrieves the results, and prints them. Finally, the SSH tunnel is closed to terminate the connection. This approach enables secure access to the database through an SSH tunnel, allowing you to interact with the PostgreSQL database from your local machine.

### Connecting using pgAdmin4 by creating SSH tunnel:

1. In order to connect to your RDS PostgreSQL database from pgAdmin4, open your pgAdmin4 application and select Servers/Register/Server as shown below:

![](fig-02.webp)

2. By following the above step a pop window will open as shown below, enter any name in the field Name. This name will be shown in the pgAdmin4.

![](fig-03.webp)

3. Then click on the Connectiontab as shown below, in the field Host name/address add the endpoint of your RDS PostgreSQL database. In the Port field enter 5432 which is the port on which PostgreSQL runs. In the usernameand password fields add your username and password, as shown below.

![](fig-04.webp)

4. Then click on the SSH Tunnel tab, here we will enter the details of EC2 Bastion host. In the Tunnel host field add the IPv4 of EC2 Bastion host. Add 22 to the tunnel port, add ec2-user as user name (if bastion host is ubuntu server then add ubuntu). Then in the Identity file field add/browse the path to your private SSH key and click on save as shown below. Once you will click on save it will start connection process to your database.

![](fig-05.webp)

5. Once you are successfully connected to your database it will appear as shown below:

![](fig-06.webp)

## Conclusion:

In conclusion, we have explored three different approaches to connect to an RDS PostgreSQL database in a private subnet. The first approach involved establishing an SSH tunnel using the terminal or command line, providing flexibility and secure access. The second approach utilized the sshtunnel library in Python, allowing us to create an SSH tunnel programmatically and interact with the database using Python. Lastly, we explored connecting through pgAdmin4, offering a graphical interface for managing the database. By understanding these approaches, you can choose the most suitable method for connecting to your RDS PostgreSQL database based on your preferences and specific use case.

## Recommended Readings:

- [DevOps: 1 — Setting up a Terraform Development Environment for AWS]({{< relref "/writing/terraform-development-environment-aws" >}})
- [Building a Secure AWS VPC with Terraform: Subnets, Internet Gateways, and More — Part-I]({{< relref "/writing/aws-vpc-virtual-private-cloud-part-1" >}})
- [Building a Secure AWS VPC with Terraform: Subnets, Internet Gateways, and More — Part-II]({{< relref "/writing/secure-aws-vpc-terraform-part-2" >}})
- [Creating a Bastion Host for Secure Access to Your AWS Infrastructure with Terraform]({{< relref "/writing/bastion-host-aws-terraform" >}})
- [RDS: Deploying Scalable and Resilient Relational Databases Using Terraform IaC]({{< relref "/writing/rds-terraform-scalable-resilient-databases" >}})

## Final Note

If you enjoyed this article and found it useful, be sure to follow me on [Medium](https://irdanish.medium.com/) and [GitHub](https://github.com/irdanish11) for more content like this. On Medium, you can find more articles on Cloud Computing, DevOps, Machine Learning and other related topics. On GitHub, you can find my open-source projects and code samples. By following me on these platforms, you can stay up-to-date with my latest work and learn more about best practices for managing infrastructure with Terraform and other cloud tools. Thanks for reading!
