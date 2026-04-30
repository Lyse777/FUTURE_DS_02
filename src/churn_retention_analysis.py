import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
ANALYSIS_DIR = ROOT / "analysis"
CHARTS_DIR = ROOT / "charts"
DASHBOARD_DIR = ROOT / "dashboard"

for directory in [PROCESSED_DIR, ANALYSIS_DIR, CHARTS_DIR, DASHBOARD_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

BLACK = "#111111"
DARK = "#1C1A18"
DARK2 = "#2A2520"
ORANGE = "#B94E0B"
ORANGE2 = "#D76816"
AMBER = "#F28C28"
CREAM = "#FFF8EF"
PAPER = "#F7EFE5"
GRAY = "#4A4744"
LIGHT_GRAY = "#D8CFC5"

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.titleweight"] = "bold"


def save_fig(path):
    plt.savefig(path, dpi=220, bbox_inches="tight", facecolor=PAPER)
    plt.close()


def load_data():
    accounts = pd.read_csv(RAW_DIR / "ravenstack_accounts.csv", parse_dates=["signup_date"])
    subs = pd.read_csv(RAW_DIR / "ravenstack_subscriptions.csv", parse_dates=["start_date", "end_date"])
    usage = pd.read_csv(RAW_DIR / "ravenstack_feature_usage.csv", parse_dates=["usage_date"])
    tickets = pd.read_csv(RAW_DIR / "ravenstack_support_tickets.csv", parse_dates=["submitted_at", "closed_at"])
    churn = pd.read_csv(RAW_DIR / "ravenstack_churn_events.csv", parse_dates=["churn_date"])
    return accounts, subs, usage, tickets, churn


def prepare_data(accounts, subs, usage, tickets, churn):
    max_date = max(
        accounts.signup_date.max(),
        subs.start_date.max(),
        usage.usage_date.max(),
        tickets.submitted_at.max(),
        churn.churn_date.max(),
    )

    subs_en = subs.merge(
        accounts[["account_id", "industry", "country", "referral_source", "signup_date"]],
        on="account_id",
        how="left",
    )
    subs_en["duration_days"] = (subs_en["end_date"].fillna(max_date) - subs_en["start_date"]).dt.days.clip(lower=0)
    subs_en["duration_months"] = subs_en["duration_days"] / 30.44
    subs_en["active_at_snapshot"] = subs_en["end_date"].isna()
    subs_en["subscription_month"] = subs_en["start_date"].dt.to_period("M").astype(str)

    churn_agg = churn.groupby("account_id").agg(
        churn_events=("churn_event_id", "count"),
        first_churn_date=("churn_date", "min"),
        last_churn_date=("churn_date", "max"),
        total_refunds_usd=("refund_amount_usd", "sum"),
        reactivation_events=("is_reactivation", "sum"),
        preceding_upgrade_churns=("preceding_upgrade_flag", "sum"),
        preceding_downgrade_churns=("preceding_downgrade_flag", "sum"),
    ).reset_index()

    usage_en = usage.merge(subs[["subscription_id", "account_id", "plan_tier"]], on="subscription_id", how="left")
    usage_agg = usage_en.groupby("account_id").agg(
        usage_events=("usage_id", "count"),
        total_usage_count=("usage_count", "sum"),
        avg_usage_count=("usage_count", "mean"),
        total_duration_hours=("usage_duration_secs", lambda s: s.sum() / 3600),
        total_errors=("error_count", "sum"),
        beta_events=("is_beta_feature", "sum"),
        active_feature_count=("feature_name", "nunique"),
    ).reset_index()
    usage_agg["error_rate_per_100_usage"] = np.where(
        usage_agg["total_usage_count"] > 0,
        usage_agg["total_errors"] / usage_agg["total_usage_count"] * 100,
        0,
    )
    usage_agg["beta_usage_share"] = np.where(
        usage_agg["usage_events"] > 0,
        usage_agg["beta_events"] / usage_agg["usage_events"],
        0,
    )

    tickets_agg = tickets.groupby("account_id").agg(
        ticket_count=("ticket_id", "count"),
        urgent_high_tickets=("priority", lambda s: ((s == "urgent") | (s == "high")).sum()),
        avg_resolution_hours=("resolution_time_hours", "mean"),
        avg_first_response_minutes=("first_response_time_minutes", "mean"),
        avg_satisfaction=("satisfaction_score", "mean"),
        escalated_tickets=("escalation_flag", "sum"),
    ).reset_index()
    tickets_agg["escalation_rate"] = np.where(
        tickets_agg["ticket_count"] > 0,
        tickets_agg["escalated_tickets"] / tickets_agg["ticket_count"],
        0,
    )
    tickets_agg["urgent_high_share"] = np.where(
        tickets_agg["ticket_count"] > 0,
        tickets_agg["urgent_high_tickets"] / tickets_agg["ticket_count"],
        0,
    )

    sub_agg = subs.groupby("account_id").agg(
        subscriptions=("subscription_id", "count"),
        current_subscriptions=("end_date", lambda s: s.isna().sum()),
        avg_mrr=("mrr_amount", "mean"),
        total_mrr_observed=("mrr_amount", "sum"),
        max_mrr=("mrr_amount", "max"),
        annual_billing_share=("billing_frequency", lambda s: (s == "annual").mean()),
        auto_renew_share=("auto_renew_flag", "mean"),
        upgrade_count=("upgrade_flag", "sum"),
        downgrade_count=("downgrade_flag", "sum"),
        trial_subscriptions=("is_trial", "sum"),
    ).reset_index()

    acct = accounts.merge(churn_agg, on="account_id", how="left") \
        .merge(usage_agg, on="account_id", how="left") \
        .merge(tickets_agg, on="account_id", how="left") \
        .merge(sub_agg, on="account_id", how="left")

    numeric_cols = acct.select_dtypes(include=[np.number]).columns
    acct[numeric_cols] = acct[numeric_cols].fillna(0)
    acct["has_churn_event"] = acct["churn_events"] > 0
    acct["first_churn_date"] = pd.to_datetime(acct["first_churn_date"])
    acct["last_churn_date"] = pd.to_datetime(acct["last_churn_date"])
    acct["account_lifetime_days"] = (acct["first_churn_date"].fillna(max_date) - acct["signup_date"]).dt.days.clip(lower=0)
    acct["account_lifetime_months"] = acct["account_lifetime_days"] / 30.44

    return acct, subs_en, usage_en, max_date


def build_monthly_trends(subs, churn, max_date):
    months = pd.period_range(subs.start_date.min().to_period("M"), max_date.to_period("M"), freq="M")
    monthly = []
    for period in months:
        month_start = period.to_timestamp()
        active_at_start = ((subs.start_date <= month_start) & (subs.end_date.isna() | (subs.end_date >= month_start))).sum()
        new_subscriptions = (subs.start_date.dt.to_period("M") == period).sum()
        churned_subscriptions = (subs.end_date.dt.to_period("M") == period).sum()
        churn_events = (churn.churn_date.dt.to_period("M") == period).sum()
        monthly.append({
            "month": str(period),
            "active_subscriptions_start": int(active_at_start),
            "new_subscriptions": int(new_subscriptions),
            "churned_subscriptions": int(churned_subscriptions),
            "subscription_churn_rate": churned_subscriptions / active_at_start if active_at_start else np.nan,
            "churn_events": int(churn_events),
        })
    return pd.DataFrame(monthly)


def build_cohorts(subs_en, max_date):
    data = subs_en.copy()
    data["cohort_month"] = data["start_date"].dt.to_period("M").astype(str)
    rows = []
    for cohort, group in data.groupby("cohort_month"):
        cohort_start = pd.Period(cohort, freq="M").to_timestamp()
        max_age_months = int(np.floor(((max_date - cohort_start).days) / 30.44))
        cohort_size = len(group)
        for age in range(13):
            if age <= max_age_months:
                retained = int((group["duration_days"] >= int(age * 30.44)).sum())
                retention_rate = retained / cohort_size
            else:
                retained = None
                retention_rate = np.nan
            rows.append({
                "cohort_month": cohort,
                "month_number": age,
                "cohort_size": int(cohort_size),
                "retained_subscriptions": retained,
                "retention_rate": retention_rate,
            })
    cohort_df = pd.DataFrame(rows)
    retention_curve = cohort_df.groupby("month_number").agg(
        eligible_cohorts=("retention_rate", lambda s: int(s.notna().sum())),
        average_retention=("retention_rate", "mean"),
        median_retention=("retention_rate", "median"),
    ).reset_index()
    cohort_matrix = cohort_df.pivot(index="cohort_month", columns="month_number", values="retention_rate")
    return cohort_df, retention_curve, cohort_matrix


def seg_table(df, col):
    out = df.groupby(col).agg(
        subscriptions=("subscription_id", "count"),
        churned_subscriptions=("churn_flag", "sum"),
        avg_mrr=("mrr_amount", "mean"),
        avg_duration_months=("duration_months", "mean"),
        active_share=("active_at_snapshot", "mean"),
    ).reset_index()
    out["subscription_churn_rate"] = out["churned_subscriptions"] / out["subscriptions"]
    mrr_at_risk = df[df["churn_flag"]].groupby(col)["mrr_amount"].sum()
    out["mrr_at_risk"] = out[col].map(mrr_at_risk).fillna(0)
    return out.sort_values("subscription_churn_rate", ascending=False)


def acct_seg_table(df, col):
    out = df.groupby(col).agg(
        accounts=("account_id", "nunique"),
        snapshot_churned_accounts=("churn_flag", "sum"),
        churn_history_accounts=("has_churn_event", "sum"),
        avg_lifetime_months=("account_lifetime_months", "mean"),
        avg_tickets=("ticket_count", "mean"),
        avg_usage_events=("usage_events", "mean"),
        avg_satisfaction=("avg_satisfaction", "mean"),
        avg_error_rate_per_100_usage=("error_rate_per_100_usage", "mean"),
    ).reset_index()
    out["snapshot_churn_rate"] = out["snapshot_churned_accounts"] / out["accounts"]
    out["churn_history_rate"] = out["churn_history_accounts"] / out["accounts"]
    return out.sort_values("snapshot_churn_rate", ascending=False)


def create_charts(retention_curve, reason_summary, monthly_df, cohort_matrix, seg_referral, seg_industry, acct):
    fig, ax = plt.subplots(figsize=(9, 5), facecolor=PAPER)
    ax.set_facecolor(PAPER)
    ax.plot(retention_curve["month_number"], retention_curve["average_retention"] * 100, marker="o", linewidth=3, color=ORANGE2)
    ax.fill_between(retention_curve["month_number"], retention_curve["average_retention"] * 100, color=ORANGE2, alpha=0.15)
    ax.set_title("Average Subscription Retention by Customer Age", color=BLACK, fontsize=16, pad=15)
    ax.set_xlabel("Months Since Subscription Start", color=GRAY)
    ax.set_ylabel("Retention Rate (%)", color=GRAY)
    ax.set_ylim(80, 101)
    ax.grid(axis="y", color=LIGHT_GRAY, alpha=0.6)
    ax.spines[["top", "right"]].set_visible(False)
    save_fig(CHARTS_DIR / "retention_curve.png")

    fig, ax = plt.subplots(figsize=(9, 5), facecolor=PAPER)
    data = reason_summary.sort_values("churn_events")
    ax.barh(data["reason_code"], data["churn_events"], color=[ORANGE if v == data["churn_events"].max() else DARK2 for v in data["churn_events"]])
    ax.set_title("Churn Events by Reason", color=BLACK, fontsize=16, pad=15)
    ax.set_xlabel("Churn Events", color=GRAY)
    ax.grid(axis="x", color=LIGHT_GRAY, alpha=0.55)
    ax.spines[["top", "right", "left"]].set_visible(False)
    for i, v in enumerate(data["churn_events"]):
        ax.text(v + 2, i, str(int(v)), va="center", color=BLACK, fontsize=10)
    save_fig(CHARTS_DIR / "churn_reasons.png")

    fig, ax1 = plt.subplots(figsize=(10, 5), facecolor=PAPER)
    x = np.arange(len(monthly_df))
    ax1.bar(x, monthly_df["churn_events"], color=ORANGE2, alpha=0.85, label="Churn events")
    ax2 = ax1.twinx()
    ax2.plot(x, monthly_df["subscription_churn_rate"] * 100, color=BLACK, marker="o", linewidth=2.5, label="Subscription churn rate")
    tick_idx = list(range(0, len(monthly_df), 3))
    ax1.set_xticks(tick_idx)
    ax1.set_xticklabels(monthly_df.loc[tick_idx, "month"], rotation=45, ha="right")
    ax1.set_title("Monthly Churn Events and Subscription Churn Rate", color=BLACK, fontsize=16, pad=15)
    ax1.grid(axis="y", color=LIGHT_GRAY, alpha=0.5)
    ax1.spines[["top", "right"]].set_visible(False)
    ax2.spines[["top"]].set_visible(False)
    lines, labels = [], []
    for axis in [ax1, ax2]:
        line, label = axis.get_legend_handles_labels()
        lines += line
        labels += label
    ax1.legend(lines, labels, loc="upper left", frameon=False)
    save_fig(CHARTS_DIR / "monthly_churn_trend.png")

    fig, ax = plt.subplots(figsize=(11, 7), facecolor=PAPER)
    cmap = LinearSegmentedColormap.from_list("orange_retention", ["#3A1C0D", "#B94E0B", "#F7C181", "#FFF8EF"])
    masked = np.ma.masked_invalid(cohort_matrix.astype(float).values)
    im = ax.imshow(masked, aspect="auto", cmap=cmap, vmin=0.80, vmax=1.0)
    ax.set_title("Subscription Cohort Retention Matrix", color=BLACK, fontsize=16, pad=15)
    ax.set_xlabel("Months Since Subscription Start", color=GRAY)
    ax.set_ylabel("Start Cohort", color=GRAY)
    ax.set_xticks(np.arange(cohort_matrix.shape[1]))
    ax.set_xticklabels(cohort_matrix.columns)
    ax.set_yticks(np.arange(cohort_matrix.shape[0]))
    ax.set_yticklabels(cohort_matrix.index, fontsize=8)
    fig.colorbar(im, ax=ax, fraction=0.026, pad=0.02)
    save_fig(CHARTS_DIR / "cohort_retention_heatmap.png")

    seg_plot = seg_referral.sort_values("snapshot_churn_rate")
    fig, ax = plt.subplots(figsize=(9, 5), facecolor=PAPER)
    ax.barh(seg_plot["referral_source"], seg_plot["snapshot_churn_rate"] * 100, color=[ORANGE if v == seg_plot["snapshot_churn_rate"].max() else DARK2 for v in seg_plot["snapshot_churn_rate"]])
    ax.set_title("Snapshot Account Churn Rate by Referral Source", color=BLACK, fontsize=16, pad=15)
    ax.set_xlabel("Churn Rate (%)", color=GRAY)
    ax.grid(axis="x", color=LIGHT_GRAY, alpha=0.55)
    ax.spines[["top", "right", "left"]].set_visible(False)
    save_fig(CHARTS_DIR / "churn_by_referral_source.png")

    seg_ind = seg_industry.sort_values("subscription_churn_rate")
    fig, ax = plt.subplots(figsize=(9, 5), facecolor=PAPER)
    ax.barh(seg_ind["industry"], seg_ind["subscription_churn_rate"] * 100, color=[ORANGE if v == seg_ind["subscription_churn_rate"].max() else DARK2 for v in seg_ind["subscription_churn_rate"]])
    ax.set_title("Subscription Churn Rate by Industry", color=BLACK, fontsize=16, pad=15)
    ax.set_xlabel("Subscription Churn Rate (%)", color=GRAY)
    ax.grid(axis="x", color=LIGHT_GRAY, alpha=0.55)
    ax.spines[["top", "right", "left"]].set_visible(False)
    save_fig(CHARTS_DIR / "churn_by_industry.png")

    fig, ax = plt.subplots(figsize=(9, 5), facecolor=PAPER)
    ax.hist(acct.loc[acct.has_churn_event, "account_lifetime_months"], bins=16, alpha=0.75, label="Accounts with churn history", color=ORANGE2)
    ax.hist(acct.loc[~acct.has_churn_event, "account_lifetime_months"], bins=16, alpha=0.65, label="No churn history", color=DARK2)
    ax.set_title("Observed Customer Lifetime Distribution", color=BLACK, fontsize=16, pad=15)
    ax.set_xlabel("Observed Lifetime / Time to First Churn (Months)", color=GRAY)
    ax.set_ylabel("Accounts", color=GRAY)
    ax.grid(axis="y", color=LIGHT_GRAY, alpha=0.55)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False)
    save_fig(CHARTS_DIR / "customer_lifetime_distribution.png")


def main():
    accounts, subs, usage, tickets, churn = load_data()
    acct, subs_en, usage_en, max_date = prepare_data(accounts, subs, usage, tickets, churn)
    monthly_df = build_monthly_trends(subs, churn, max_date)
    cohort_df, retention_curve, cohort_matrix = build_cohorts(subs_en, max_date)

    reason_summary = churn.groupby("reason_code").agg(
        churn_events=("churn_event_id", "count"),
        affected_accounts=("account_id", "nunique"),
        refunds_usd=("refund_amount_usd", "sum"),
        reactivation_events=("is_reactivation", "sum"),
    ).sort_values("churn_events", ascending=False).reset_index()
    reason_summary["event_share"] = reason_summary["churn_events"] / reason_summary["churn_events"].sum()

    seg_referral = acct_seg_table(acct, "referral_source")
    seg_industry_sub = seg_table(subs_en, "industry")

    acct.to_csv(PROCESSED_DIR / "account_level_retention_dataset.csv", index=False)
    subs_en.to_csv(PROCESSED_DIR / "subscription_level_cleaned.csv", index=False)
    monthly_df.to_csv(PROCESSED_DIR / "monthly_retention_trends.csv", index=False)
    cohort_df.to_csv(PROCESSED_DIR / "cohort_retention_long.csv", index=False)

    reason_summary.to_csv(ANALYSIS_DIR / "churn_reason_summary.csv", index=False)
    seg_table(subs_en, "plan_tier").to_csv(ANALYSIS_DIR / "subscription_churn_by_plan.csv", index=False)
    seg_table(subs_en, "billing_frequency").to_csv(ANALYSIS_DIR / "subscription_churn_by_billing_frequency.csv", index=False)
    seg_table(subs_en, "country").to_csv(ANALYSIS_DIR / "subscription_churn_by_country.csv", index=False)
    seg_industry_sub.to_csv(ANALYSIS_DIR / "subscription_churn_by_industry.csv", index=False)
    seg_referral.to_csv(ANALYSIS_DIR / "account_churn_by_referral_source.csv", index=False)
    acct_seg_table(acct, "industry").to_csv(ANALYSIS_DIR / "account_churn_by_industry.csv", index=False)
    acct_seg_table(acct, "country").to_csv(ANALYSIS_DIR / "account_churn_by_country.csv", index=False)
    acct_seg_table(acct, "is_trial").to_csv(ANALYSIS_DIR / "account_churn_by_trial_status.csv", index=False)
    monthly_df.to_csv(ANALYSIS_DIR / "monthly_churn_trends.csv", index=False)
    cohort_matrix.to_csv(ANALYSIS_DIR / "cohort_retention_matrix.csv")
    retention_curve.to_csv(ANALYSIS_DIR / "retention_curve.csv", index=False)

    create_charts(retention_curve, reason_summary, monthly_df, cohort_matrix, seg_referral, seg_industry_sub, acct)

    print("Analysis complete.")
    print(f"Dashboard and charts saved in: {DASHBOARD_DIR}")
    print(f"Analysis tables saved in: {ANALYSIS_DIR}")


if __name__ == "__main__":
    main()
