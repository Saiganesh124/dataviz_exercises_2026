# Monitor: "How is the business performing?"
# Squiggle level 1: the KPIs say WHAT happened; the tabs are SIDEWAYS views
# (when? where? who?) at the same level of detail

import calendar
import streamlit as st
import plotly.express as px
from utils import load_data, kpis

df = load_data()
latest = df['order_year'].max()
this_year = df[df['order_year'] == latest]
last_year = df[df['order_year'] == latest - 1]
now, before = kpis(this_year), kpis(last_year)

st.title('How is the business performing?')
st.caption(f'Superstore orders, {latest} compared with {latest - 1}. '
           f'The small charts in the cards show {latest} month by month.')

# KPI band -- the 5-second test

monthly = this_year.groupby('order_month').agg(
    sales=('sales', 'sum'),
    profit=('profit', 'sum'),
    orders=('order_id', 'nunique')
)

monthly['margin'] = monthly['profit'] / monthly['sales']

growth = {
    k: now[k] / before[k] - 1
    for k in ['sales', 'profit', 'orders']
}

margin_change = (now['margin'] - before['margin']) * 100


def tone(change):
    # Blue = good, orange = needs attention
    return 'blue' if change >= 0 else 'orange'


c1, c2, c3, c4 = st.columns(4)

c1.metric(
    'Sales',
    f"${now['sales']:,.0f}",
    f"{growth['sales']:+.1%} vs {latest - 1}",
    delta_color=tone(growth['sales']),
    border=True,
    chart_data=monthly['sales'],
    chart_type='area'
)

c2.metric(
    'Profit',
    f"${now['profit']:,.0f}",
    f"{growth['profit']:+.1%} vs {latest - 1}",
    delta_color=tone(growth['profit']),
    border=True,
    chart_data=monthly['profit'],
    chart_type='area'
)

c3.metric(
    'Profit margin',
    f"{now['margin']:.1%}",
    f"{margin_change:+.1f} pts vs {latest - 1}",
    delta_color=tone(margin_change),
    border=True,
    chart_data=monthly['margin'],
    chart_type='area'
)

c4.metric(
    'Orders',
    f"{now['orders']:,}",
    f"{growth['orders']:+.1%} vs {latest - 1}",
    delta_color=tone(growth['orders']),
    border=True,
    chart_data=monthly['orders'],
    chart_type='bar'
)


# Tabs: SIDEWAYS views
# New Where tab added for Lecture 11 assignment

tab_time, tab_where, tab_who = st.tabs(
    ['Over time', 'Where', 'Who']
)


# TAB 1: OVER TIME

with tab_time:

    by_month = (
        df.assign(month=df['order_date'].dt.month)
        .groupby(['order_year', 'month'], as_index=False)['sales']
        .sum()
    )

    by_month['highlight'] = by_month['order_year'].eq(latest).map(
        {True: str(latest), False: 'Earlier years'}
    )

    fig = px.line(
        by_month,
        x='month',
        y='sales',
        color='highlight',
        line_group='order_year',
        color_discrete_map={
            str(latest): '#2E75B6',
            'Earlier years': '#AAAAAA'
        },
        category_orders={
            'highlight': ['Earlier years', str(latest)]
        },
        custom_data=['order_year'],
        title=f"Monthly sales, {df['order_year'].min()}-{latest}",
        template='plotly_white'
    )

    fig.update_traces(
        line_width=1.5,
        hovertemplate='%{customdata[0]}, month %{x}: %{y:$,.0f}<extra></extra>'
    )

    fig.update_traces(
        line_width=3,
        selector={'name': str(latest)}
    )

    fig.update_layout(showlegend=False)

    fig.update_xaxes(
        title=None,
        showgrid=False,
        tickvals=list(range(1, 13)),
        ticktext=list(calendar.month_abbr)[1:]
    )

    fig.update_yaxes(
        title=None,
        tickformat='$,.0f',
        rangemode='tozero'
    )

    dec = by_month[by_month['month'] == 12].set_index(
        'order_year'
    )['sales']

    fig.add_annotation(
        x=12,
        y=dec[latest],
        text=str(latest),
        showarrow=False,
        xanchor='left',
        xshift=8,
        font={'color': '#2E75B6', 'size': 13}
    )

    fig.add_annotation(
        x=12,
        y=dec.drop(latest).max(),
        text='Earlier years',
        showarrow=False,
        xanchor='left',
        xshift=8,
        font={'color': 'slategrey'}
    )

    st.plotly_chart(fig, width='stretch')


# TAB 2: WHERE
# Lecture 11 Assignment - Task 1
with tab_where:

    # State-wise profit margin

    state_summary = (
        this_year
        .groupby(['state', 'state_code'], as_index=False)
        .agg(
            sales=('sales', 'sum'),
            profit=('profit', 'sum')
        )
    )

    state_summary['margin'] = (
        state_summary['profit'] / state_summary['sales']
    )

    # Region-wise profit margin

    region_summary = (
        this_year
        .groupby('region', as_index=False)
        .agg(
            sales=('sales', 'sum'),
            profit=('profit', 'sum')
        )
    )

    region_summary['margin'] = (
        region_summary['profit'] / region_summary['sales']
    )

    region_summary = region_summary.sort_values('margin')

    region_summary['performance'] = (
        region_summary['margin'].ge(0)
        .map({True: 'Profit', False: 'Loss'})
    )

    # Display charts side by side

    col_map, col_region = st.columns([3, 2])

    # Chart 1: US state-wise profit margin map

    with col_map:

        fig_map = px.choropleth(
            state_summary,
            locations='state_code',
            locationmode='USA-states',
            scope='usa',
            color='margin',
            hover_name='state',
            hover_data={
                'state_code': False,
                'sales': ':$,.0f',
                'profit': ':$,.0f',
                'margin': ':.1%'
            },
            color_continuous_scale=[
                '#E67E22',
                '#F5F5F5',
                '#2E75B6'
            ],
            color_continuous_midpoint=0,
            labels={'margin': 'Profit margin'},
            title=f'Profit margin by US state, {latest}',
            template='plotly_white'
        )

        fig_map.update_layout(
            height=450,
            margin=dict(l=0, r=0, t=60, b=0),
            coloraxis_colorbar=dict(
                title='Margin',
                tickformat='.0%'
            )
        )

        st.plotly_chart(fig_map, width='stretch')

    # Chart 2: Region-wise horizontal bar chart

    with col_region:

        fig_region = px.bar(
            region_summary,
            x='margin',
            y='region',
            orientation='h',
            color='performance',
            color_discrete_map={
                'Profit': '#2E75B6',
                'Loss': '#E67E22'
            },
            hover_data={
                'sales': ':$,.0f',
                'profit': ':$,.0f',
                'margin': ':.1%',
                'performance': False
            },
            labels={
                'margin': 'Profit margin',
                'region': ''
            },
            title=f'Profit margin by region, {latest}',
            template='plotly_white'
        )

        fig_region.update_traces(
            texttemplate='%{x:.1%}',
            textposition='outside',
            cliponaxis=False,
            marker_line_width=0
        )

        fig_region.update_layout(
            height=450,
            showlegend=False,
            bargap=0.4,
            margin=dict(l=0, r=45, t=60, b=0)
        )

        fig_region.update_xaxes(
            title=None,
            tickformat='.0%',
            showgrid=False,
            zeroline=True
        )

        fig_region.update_yaxes(
            title=None,
            showgrid=False,
            categoryorder='array',
            categoryarray=region_summary['region'].tolist()
        )

        st.plotly_chart(fig_region, width='stretch')


# TAB 3: WHO

with tab_who:

    seg = (
        df[df['order_year'] >= latest - 1]
        .groupby(['segment', 'order_year'], as_index=False)[
            ['sales', 'profit']
        ]
        .sum()
        .assign(
            margin=lambda d: d['profit'] / d['sales'],
            year=lambda d: d['order_year'].astype(str)
        )
    )

    order = (
        seg[seg['order_year'] == latest]
        .sort_values('sales', ascending=False)['segment']
        .tolist()
    )

    fig = px.bar(
        seg,
        x='margin',
        y='segment',
        color='year',
        orientation='h',
        barmode='group',
        color_discrete_map={
            str(latest): '#2E75B6',
            str(latest - 1): '#AAAAAA'
        },
        category_orders={
            'segment': order,
            'year': [str(latest), str(latest - 1)]
        },
        hover_data={
            'sales': ':$,.0f',
            'year': True,
            'margin': ':.1%'
        },
        labels={
            'margin': 'Profit margin',
            'segment': '',
            'year': 'Year',
            'sales': 'Sales'
        },
        title=f'Profit margin by customer segment, {latest - 1} and {latest}',
        template='plotly_white'
    )

    fig.update_traces(
        texttemplate='%{x:.1%}',
        textposition='outside',
        cliponaxis=False,
        marker_line_width=0
    )

    fig.update_layout(
        height=500,
        title_x=0,
        bargap=0.35,
        bargroupgap=0.05,
        legend={
            'title': None,
            'orientation': 'h',
            'x': 0,
            'y': 1.1,
            'traceorder': 'reversed'
        }
    )

    fig.update_xaxes(visible=False)
    fig.update_yaxes(showgrid=False)

    st.plotly_chart(fig, width='stretch')