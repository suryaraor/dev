---
layout: concept
track: ops
n: 19
slug: infrastructure-as-code
title: "Infrastructure as Code with Terraform"
gist: "Declare cloud resources (networks, databases, clusters, IAM) in version-controlled code, review plans before applying, and keep environments consistent."
layers: [container, db]
permalink: /ops/infrastructure-as-code/
---

<div class="intro" markdown="1">

**New to this? Start here.**

Your Spring Boot service needs a managed PostgreSQL, a Kafka cluster, an object storage bucket, IAM roles and DNS records. Clicking them together in a cloud console works once and becomes a mystery six months later: nobody knows which settings were changed, staging differs from production, and recreating anything is guesswork.

**Infrastructure as code** (IaC) declares those resources in files kept in Git. **Terraform** (or its open-source fork **OpenTofu**) compares the declared state with reality and produces a **plan** of changes; after review, **apply** makes them. Changes are reviewed like code, environments are built from the same modules, and the history shows who changed what.

**Words you'll meet below**

- **IaC**: managing infrastructure through declarative, versioned code.
- **Provider**: a Terraform plugin for an API (AWS, GCP, Azure, Kubernetes).
- **Resource / data source**: something Terraform manages / something it only reads.
- **State**: Terraform's record of managed resources, stored remotely with locking.
- **Plan / apply**: preview changes / execute them.
- **Module**: a reusable group of resources.
- **Drift**: differences between code and real infrastructure.

</div>

<details class="context" markdown="1">
<summary>Background &amp; big picture</summary>

**The bigger picture.** Terraform (2014) popularised multi-cloud declarative IaC; HashiCorp's 2023 licence change led to the OpenTofu fork. Alternatives include Pulumi and AWS CDK (real programming languages), CloudFormation and Bicep (cloud-specific), and Crossplane (Kubernetes-native).

**In this track.** IaC provisions what [Kubernetes]({{ site.baseurl }}/ops/kubernetes-basics/) runs on and what [GitOps]({{ site.baseurl }}/ops/gitops/) deploys into, and sets up identities used by [Kubernetes security]({{ site.baseurl }}/ops/k8s-security/). Database choices come from the DB track, for example [replication]({{ site.baseurl }}/db/replication/) and [backup and recovery]({{ site.baseurl }}/db/backup-recovery/).

**Where it shows up.** `infra/` repositories, pull requests with plan output, platform team modules, and incidents caused by manual console changes.

</details>

## The idea

- **Remote state with locking** (S3 with locking, GCS, Terraform Cloud); never local state for shared infrastructure.
- **Modules** for repeated patterns (a service's database plus secrets plus IAM).
- **Environments** as separate state and variables, using the same modules.
- **Plan in CI on pull requests**, apply after review from CI with short-lived credentials.
- **No secrets in code or state outputs**; state may contain sensitive values, so restrict access and encrypt it.
- **Detect drift** with scheduled plans.
- **Protect critical resources** (`prevent_destroy`, deletion protection on databases).

## In code

```hcl
module "orders_db" {
  source            = "./modules/postgres"
  name              = "orders-prod"
  engine_version    = "16.6"
  instance_class    = "db.r6g.large"
  multi_az          = true
  backup_retention  = 14
  deletion_protection = true
}

resource "aws_s3_bucket" "invoices" {
  bucket = "acme-orders-invoices-prod"
  lifecycle { prevent_destroy = true }
}

resource "aws_iam_role" "orders_s3_read" {
  name               = "orders-s3-read"
  assume_role_policy = data.aws_iam_policy_document.orders_irsa_trust.json   # workload identity trust
}
```

```bash
terraform init -backend-config=envs/prod/backend.hcl
terraform plan -var-file=envs/prod/terraform.tfvars -out=plan.bin
terraform show -no-color plan.bin      # posted to the pull request for review
terraform apply plan.bin               # only the reviewed plan
```

## Pitfalls & production gotchas

- **Manual console changes** causing drift and surprise plans.
- **Local or unlocked state**, leading to corrupted or conflicting applies.
- **One giant state** for everything, making plans slow and risky.
- **Plans nobody reads**, approving "destroy and recreate" on a database.
- **Secrets in variables files** committed to Git.

## Interview angle

> **What is infrastructure as code?** Managing infrastructure through declarative, version-controlled definitions applied by tooling, instead of manual changes.
>
> **What is Terraform state and why store it remotely?** The mapping between code and real resources; remote storage with locking lets teams share it safely.
>
> **How do you make infrastructure changes safely?** Review the plan in a pull request, apply exactly that plan from CI, protect critical resources, and detect drift.

## My notes

<p class="empty">Nothing here yet.</p>
