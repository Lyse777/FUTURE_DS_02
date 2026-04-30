# Customer Retention & Churn Analysis Report

## 1. Executive Summary

This report analyzes customer retention and churn for a SaaS-style business using the **RavenStack Synthetic SaaS Dataset**.

The business has **500 accounts**, **5,000 subscriptions**, **25,000 feature-usage records**, **2,000 support tickets**, and **600 churn events**.

The analysis shows that churn is driven by a combination of product value, feature fit, budget pressure, support experience, and acquisition quality. The most important takeaway is that churn risk appears early in the subscription lifecycle, meaning the business should focus heavily on onboarding, activation, and early customer success.

## 2. Dataset and Business Context

The dataset represents a synthetic SaaS company named RavenStack. It includes account profiles, subscriptions, feature usage, support tickets, and churn events.

This type of analysis is important for subscription businesses because retaining customers directly protects recurring revenue and improves growth efficiency.

## 3. Analysis Questions

This report answers the following questions:

1. Why are customers leaving?
2. Which customer segments are most likely to churn?
3. How long do customers typically stay active?
4. What factors appear to influence customer retention?
5. What actions can the business take to reduce customer loss?

## 4. Data Cleaning and Preparation

The raw CSV files were cleaned and connected using `account_id` and `subscription_id`.

### Cleaning and preparation steps

- Converted signup, subscription, churn, usage, and support dates into proper date formats
- Standardized boolean fields such as churn flags, trial flags, upgrades, downgrades, auto-renewal, and escalations
- Linked subscriptions to account profile information
- Linked feature usage records to subscriptions and accounts
- Aggregated support tickets at the account level
- Aggregated churn events at the account level
- Created customer lifetime metrics
- Created monthly churn trends
- Created subscription cohort retention tables
- Created churn segmentation tables by plan, country, industry, referral source, billing frequency, and trial status

## 5. Churn Definitions Used

This dataset contains three useful churn views:

| Churn View | Source | Meaning |
|---|---|---|
| Snapshot account churn | `accounts.churn_flag` | Current account-level churn status |
| Subscription churn | `subscriptions.churn_flag` and `end_date` | Whether a subscription ended |
| Churn-event history | `churn_events` | Historical churn events, including possible reactivation behavior |

These definitions were kept separate because each one answers a different business question.

## 6. KPI Summary

| Metric | Result |
|---|---:|
| Accounts analyzed | 500 |
| Subscriptions analyzed | 5,000 |
| Feature usage records | 25,000 |
| Support tickets | 2,000 |
| Churn events | 600 |
| Snapshot account churn rate | 22.0% |
| Subscription churn rate | 9.7% |
| Accounts with churn-event history | 70.4% |
| Reactivation event rate | 10.2% |
| Median time to first churn event | 2.7 months |
| Median duration of churned subscriptions | 1.4 months |
| Average 3-month subscription retention | 97.2% |
| Average 12-month subscription retention | 90.9% |
| MRR tied to churned subscriptions | $1,179,139 |

## 7. Churn Pattern Analysis

The snapshot account churn rate is **22.0%**, while the subscription churn rate is **9.7%**.

At the same time, **70.4%** of accounts have at least one churn event recorded. This means churn history is broader than current churn status, likely because churn events can capture repeated churn behavior, reactivation, or subscription-level churn movement.

The largest monthly subscription churn rate occurred in **2024-12**, with a churn rate of **5.1%**.

## 8. Churn Reasons

The top churn reason is **features**, with **114 churn events**.

Churn reasons are distributed across the following categories:

| Reason | Interpretation |
|---|---|
| Features | Customers may not be finding enough product value or needed functionality |
| Budget | Customers may be cost-sensitive or unable to justify spend |
| Support | Customer service experience may be affecting retention |
| Competitor | Customers may be switching to alternatives |
| Pricing | Price may not match perceived value |
| Unknown | Churn reason was not captured clearly |

This suggests that churn is not caused by one single problem. The business should address retention through product adoption, support quality, pricing strategy, and customer success.

## 9. Cohort Retention Analysis

Cohort retention was calculated using subscription start month and months since subscription start.

Average retention among eligible cohorts was:

| Customer Age | Average Retention |
|---|---:|
| Month 3 | 97.2% |
| Month 12 | 90.9% |

The retention curve shows that most subscriptions remain active, but churned subscriptions tend to leave early. The median duration for churned subscriptions is only **1.4 months**.

This makes early lifecycle engagement a very important retention opportunity.

## 10. Customer Lifetime Trends

Accounts with churn history have a median time to first churn event of **2.7 months**.

Accounts without churn history have a median observed age of **10.0 months**.

This suggests that accounts that survive the early stage are more likely to remain active longer.

## 11. Segment Analysis

### Referral source

Event-sourced accounts have the highest snapshot churn rate at **30.2%**.

Partner-sourced accounts have a much lower snapshot churn rate at **14.6%**.

This suggests that partner-sourced customers may be better qualified or have stronger product fit.

### Industry

The DevTools segment has the highest snapshot churn rate at **31.0%**.

This may indicate that DevTools customers require more technical onboarding, clearer documentation, or stronger feature fit.

### Trial status

Trial accounts have a snapshot churn rate of **25.8%**, compared with **21.1%** for non-trial accounts.

This suggests that trial conversion and early value realization should be improved.

### Downgrades

Downgraded subscriptions have a churn rate of **11.5%**, compared with **9.6%** for non-downgraded subscriptions.

A downgrade is a clear retention warning sign.

## 12. Key Retention Drivers

The main retention drivers visible in the data are:

1. **Feature value** - feature-related churn is the largest churn reason.
2. **Early activation** - churned subscriptions have a short median duration.
3. **Acquisition quality** - event-sourced accounts show higher snapshot churn.
4. **Plan movement** - downgrades are associated with higher subscription churn.
5. **Segment fit** - DevTools accounts have higher churn risk.
6. **Support experience** - support appears as one of the top churn reasons.

## 13. Recommendations

### Recommendation 1: Build a 30-day onboarding program

The business should focus on the first month of the customer lifecycle.

Actions:

- Create an onboarding checklist
- Track whether customers use key features in the first week
- Trigger customer success outreach for low-usage accounts
- Provide onboarding calls for high-value accounts
- Create tutorials for common setup problems

### Recommendation 2: Improve feature adoption

Since feature-related churn is the top churn reason, the product team should help customers discover value faster.

Actions:

- Identify features used most by retained customers
- Create feature adoption campaigns
- Add in-app guidance for underused features
- Send use-case based emails
- Build dashboards to track feature adoption by customer segment

### Recommendation 3: Treat downgrades as churn-risk signals

Downgrades should automatically trigger a retention workflow.

Actions:

- Flag downgraded subscriptions
- Ask customers why they downgraded
- Offer right-sized plan recommendations
- Monitor usage after downgrade
- Follow up before the next renewal

### Recommendation 4: Improve event-channel acquisition quality

Event-sourced accounts have the highest snapshot churn rate.

Actions:

- Review event messaging
- Set clearer expectations before signup
- Qualify event leads better
- Compare event leads against partner leads
- Create event-specific onboarding journeys

### Recommendation 5: Address budget, pricing, and competitor churn

Budget, pricing, and competitor-related churn events show that customers may not fully see the product value.

Actions:

- Create save-offer playbooks
- Improve ROI messaging
- Offer annual plans or volume discounts
- Give customer success teams pricing objection scripts
- Compare lost accounts by plan tier and segment

### Recommendation 6: Strengthen support experience

Support is one of the major churn reasons.

Actions:

- Monitor urgent and high-priority tickets
- Improve first-response time targets
- Track satisfaction after support closure
- Route repeated support problems to customer success
- Review escalated accounts for churn risk

### Recommendation 7: Build a retention command center

The business should monitor churn every month.

Recommended dashboard sections:

- Churn rate over time
- Churn reasons
- Cohort retention
- Churn by referral source
- Churn by industry
- Downgrade-risk accounts
- Feature adoption metrics
- Support-risk metrics

## 14. Conclusion

This analysis shows that customer churn is influenced by early customer experience, feature adoption, pricing pressure, support experience, and acquisition quality.

The strongest opportunity is to reduce early churn by improving onboarding and helping customers experience value quickly. The business should also treat downgrades, event-sourced accounts, and DevTools accounts as higher-risk areas that need targeted retention strategies.

The final dashboard and report provide a complete view of churn patterns, retention trends, customer lifetime behavior, and actionable recommendations for reducing customer loss.
