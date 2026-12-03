"""Create the two cost budgets with boto3 (same settings as main.tf).
Used on the local moto mock, where Terraform can't manage budgets; also works on real AWS
(`AWS_ENDPOINT_URL` unset) if you prefer a script to Terraform. Add notifications in the console or main.tf."""
import os
import boto3

kw = {"endpoint_url": os.environ["AWS_ENDPOINT_URL"]} if os.environ.get("AWS_ENDPOINT_URL") else {}
acct = boto3.client("sts", **kw).get_caller_identity()["Account"]
b = boto3.client("budgets", **kw)
for name, amount in [("My Zero-Spend Budget", "0.01"), ("Monthly Cost Budget", "10")]:
    b.create_budget(AccountId=acct, Budget={"BudgetName": name, "BudgetType": "COST", "TimeUnit": "MONTHLY",
                                            "BudgetLimit": {"Amount": amount, "Unit": "USD"}})
    print("created budget:", name, amount, "USD/month")
