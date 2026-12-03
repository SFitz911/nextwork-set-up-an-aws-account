# New AWS account checklist (human steps; not done here)

- [ ] Sign up at https://aws.amazon.com/ (needs email, phone verification, and a payment card)
- [ ] Choose the Basic (free) support plan
- [ ] **Secret mission:** enable MFA on the root user (IAM → Security credentials → Assign MFA device; an authenticator app or passkey)
- [ ] Create an IAM admin user (or IAM Identity Center user) for daily work; stop using root
- [ ] Turn on billing alerts: Billing → Billing preferences → "Receive AWS Free Tier alerts" + "Receive CloudWatch billing alerts"
- [ ] `terraform apply` this repo (with the admin user's profile) to create the zero-spend + monthly budgets
- [ ] Learn the Free Tier types: *always free*, *12 months free* (older accounts) / credit-based free plan (new accounts), and *trials*
