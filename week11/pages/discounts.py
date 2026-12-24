# Diagnose: "How do discounts affect profit?"
# Lecture 11 Assignment - Task 2

import streamlit as st
from utils import load_data, kpis


# Load dataset

df = load_data()

latest = df['order_year'].max()

this_year = df[df['order_year'] == latest]


# Page title

st.title('How do discounts affect profit?')

st.caption(
    f'Superstore orders, {latest}. '
    'Comparison of discounted and full-price order lines.'
)


# Separate discounted and full-price order lines

discounted = this_year[this_year['discount'] > 0]

full_price = this_year[this_year['discount'] == 0]


# KPI 1: Share of sales sold at a discount

total_sales = this_year['sales'].sum()

discounted_sales = discounted['sales'].sum()

discounted_share = discounted_sales / total_sales


# KPI 2: Discounted profit margin

discounted_margin = kpis(discounted)['margin']

full_price_margin = kpis(full_price)['margin']

margin_gap = (discounted_margin - full_price_margin) * 100


# KPI 3: Number of loss-making order lines

loss_making_lines = (this_year['profit'] < 0).sum()


# Display the three KPI cards

c1, c2, c3 = st.columns(3)

c1.metric(
    'Discounted sales share',
    f'{discounted_share:.1%}',
    border=True
)

c2.metric(
    'Discounted profit margin',
    f'{discounted_margin:.1%}',
    delta=f'{margin_gap:+.1f} pts vs full price',
    delta_color='blue' if margin_gap >= 0 else 'orange',
    border=True
)

c3.metric(
    'Loss-making order lines',
    f'{loss_making_lines:,}',
    border=True
)