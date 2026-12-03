# Guardrails for a brand-new AWS account (the account itself must be created by a human, with a card).
variable "alert_email" {
  description = "Where budget alerts go"
  type        = string
  default     = "you@example.com"
}

resource "aws_budgets_budget" "zero_spend" {
  # moto's Budgets API is missing calls the provider needs (tags, subscribers), so on the mock
  # these two budgets are created by create_budgets.py instead (same settings).
  count        = local.mock ? 0 : 1
  name         = "My Zero-Spend Budget"
  budget_type  = "COST"
  limit_amount = "0.01"
  limit_unit   = "USD"
  time_unit    = "MONTHLY"
  # moto can't read back notification subscribers, so the alert block is only added against real AWS.
  dynamic "notification" {
    for_each = local.mock ? [] : [1]
    content {
      comparison_operator        = "GREATER_THAN"
      threshold                  = 0.01
      threshold_type             = "ABSOLUTE_VALUE"
      notification_type          = "ACTUAL"
      subscriber_email_addresses = [var.alert_email]
    }
  }
}

resource "aws_budgets_budget" "monthly" {
  # moto's Budgets API is missing calls the provider needs (tags, subscribers), so on the mock
  # these two budgets are created by create_budgets.py instead (same settings).
  count        = local.mock ? 0 : 1
  name         = "Monthly Cost Budget"
  budget_type  = "COST"
  limit_amount = "10"
  limit_unit   = "USD"
  time_unit    = "MONTHLY"
  # moto can't read back notification subscribers, so the alert block is only added against real AWS.
  dynamic "notification" {
    for_each = local.mock ? [] : [1]
    content {
      comparison_operator        = "GREATER_THAN"
      threshold                  = 80
      threshold_type             = "PERCENTAGE"
      notification_type          = "FORECASTED"
      subscriber_email_addresses = [var.alert_email]
    }
  }
}

# An IAM admin user for daily work, so the root user can be locked away (with MFA) after setup.
resource "aws_iam_user" "admin" {
  name = "nextwork-iam-admin"
}

resource "aws_iam_user_policy_attachment" "admin" {
  user       = aws_iam_user.admin.name
  policy_arn = "arn:aws:iam::aws:policy/AdministratorAccess"
}

resource "aws_iam_account_password_policy" "strict" {
  minimum_password_length        = 14
  require_symbols                = true
  require_numbers                = true
  require_uppercase_characters   = true
  require_lowercase_characters   = true
  allow_users_to_change_password = true
}

output "budgets" { value = ["My Zero-Spend Budget", "Monthly Cost Budget"] }
output "admin_user" { value = aws_iam_user.admin.name }
