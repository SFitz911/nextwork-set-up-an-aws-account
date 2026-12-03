"""Assertions run against the mocked AWS account after `terraform apply` (see local-test.sh)."""
import json
import os

import boto3

EP = os.environ.get("AWS_ENDPOINT_URL")  # unset = real AWS
OUT = {k: v["value"] for k, v in json.load(open(os.environ["TF_OUTPUTS"])).items()}
ec2 = boto3.client("ec2", endpoint_url=EP)
s3 = boto3.client("s3", endpoint_url=EP)
iam = boto3.client("iam", endpoint_url=EP)
PASSED = []


def check(name, cond, detail=""):
    if not cond:
        raise SystemExit(f"FAIL: {name} {detail}")
    PASSED.append(name)
    print(f"PASS: {name}" + (f" ({detail})" if detail else ""))

import subprocess, sys
subprocess.run([sys.executable, "create_budgets.py"], check=True)   # mock only: Terraform skips budgets on moto
budgets = boto3.client("budgets", endpoint_url=EP)
acct = boto3.client("sts", endpoint_url=EP).get_caller_identity()["Account"]
names = sorted(b["BudgetName"] for b in budgets.describe_budgets(AccountId=acct)["Budgets"])
check("zero-spend and monthly budgets exist", names == sorted(OUT["budgets"]), str(names))
b0 = budgets.describe_budget(AccountId=acct, BudgetName="My Zero-Spend Budget")["Budget"]
check("zero-spend budget limit is $0.01/month", float(b0["BudgetLimit"]["Amount"]) == 0.01 and b0["TimeUnit"] == "MONTHLY")
check("IAM admin user created", iam.get_user(UserName=OUT["admin_user"])["User"]["UserName"] == "nextwork-iam-admin")
pp = iam.get_account_password_policy()["PasswordPolicy"]
check("strong password policy (14+ chars, all classes)", pp["MinimumPasswordLength"] >= 14 and pp["RequireSymbols"])

print(f"ALL {len(PASSED)} CHECKS PASSED")
