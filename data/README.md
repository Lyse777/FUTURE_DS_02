# Dataset Information

## Dataset Used

This project uses the **RavenStack Synthetic SaaS Dataset**.

Dataset credit: **River @ Rivalytics**

The dataset is fully synthetic and is designed for SaaS analytics, customer retention, churn analysis, support analytics, subscription analytics, and feature-usage analysis.

## Raw Files

The raw data is stored in `data/raw/`.

| File | Description |
|---|---|
| `ravenstack_accounts.csv` | Customer account-level information |
| `ravenstack_subscriptions.csv` | Subscription lifecycle and billing details |
| `ravenstack_feature_usage.csv` | Feature activity and product usage |
| `ravenstack_support_tickets.csv` | Support tickets, satisfaction, and escalations |
| `ravenstack_churn_events.csv` | Churn events, reasons, refunds, and reactivations |

## Processed Files

The processed data is stored in `data/processed/`.

| File | Description |
|---|---|
| `account_level_retention_dataset.csv` | Account-level dataset combining churn, usage, support, and subscription metrics |
| `subscription_level_cleaned.csv` | Cleaned and enriched subscription-level data |
| `monthly_retention_trends.csv` | Monthly active subscriptions, churned subscriptions, churn events, and churn rate |
| `cohort_retention_long.csv` | Long-format cohort retention table |
| `support_usage_account_metrics.csv` | Account-level support and feature usage metrics |

## Data Note

This dataset contains multiple churn views:

- Account snapshot churn
- Subscription churn
- Churn-event history

The analysis keeps these definitions separate because they answer different business questions.
