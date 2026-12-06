import random
from datetime import datetime

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Shop Sales & Inventory",
    page_icon="🛍️",
    layout="wide",
)

# -----------------------------
# 1. Sample shop data
# -----------------------------
PRODUCTS = [
    {"name": "Coffee", "price": 12.50, "stock": 42, "category": "Drinks"},
    {"name": "Tea", "price": 8.00, "stock": 35, "category": "Drinks"},
    {"name": "Water Bottle", "price": 5.00, "stock": 60, "category": "Drinks"},
    {"name": "Sandwich", "price": 15.00, "stock": 18, "category": "Food"},
    {"name": "Croissant", "price": 7.50, "stock": 24, "category": "Food"},
    {"name": "Chocolate Cake", "price": 18.00, "stock": 12, "category": "Food"},
    {"name": "Notebook", "price": 6.50, "stock": 50, "category": "Stationery"},
    {"name": "Pen Set", "price": 9.00, "stock": 28, "category": "Stationery"},
    {"name": "Tote Bag", "price": 22.00, "stock": 15, "category": "Accessories"},
    {"name": "Travel Mug", "price": 25.00, "stock": 9, "category": "Accessories"},
]

if "shop_products" not in st.session_state:
    st.session_state.shop_products = [item.copy() for item in PRODUCTS]
    st.session_state.total_revenue = 0.0
    st.session_state.units_sold = 0
    st.session_state.transactions = 0
    st.session_state.selected_product = PRODUCTS[0]["name"]
    st.session_state.last_sale = "Waiting for the first simulated sale"

def make_sale():
    """Create one small simulated sale and update stock and revenue."""
    available = [
        item for item in st.session_state.shop_products if item["stock"] > 0
    ]
    if not available:
        return

    product = random.choice(available)
    quantity = random.randint(1, min(3, product["stock"]))
    product["stock"] -= quantity
    sale_total = quantity * product["price"]

    st.session_state.total_revenue += sale_total
    st.session_state.units_sold += quantity
    st.session_state.transactions += 1
    st.session_state.last_sale = (
        f"{quantity} × {product['name']} — RM {sale_total:,.2f}"
    )

def stock_status(stock):
    if stock == 0:
        return "Out of stock"
    if stock <= 10:
        return "Low stock"
    return "Healthy"

def build_3d_chart(products):
    names = [p["name"] for p in products]
    quantities = [
        PRODUCTS[i]["stock"] - p["stock"] for i, p in enumerate(products)
    ]
    stocks = [p["stock"] for p in products]
    prices = [p["price"] for p in products]

    # Each product is a point in 3D:
    # X = product, Y = units sold, Z = current inventory.
    fig = go.Figure(
        data=[
            go.Scatter3d(
                x=list(range(len(products))),
                y=quantities,
                z=stocks,
                mode="markers+text",
                text=names,
                textposition="top center",
                customdata=[[names[i], quantities[i], stocks[i], prices[i]]
                            for i in range(len(products))],
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "Units sold: %{customdata[1]}<br>"
                    "Stock remaining: %{customdata[2]}<br>"
                    "Unit price: RM %{customdata[3]:.2f}"
                    "<extra></extra>"
                ),
                marker=dict(
                    size=[max(6, min(18, 7 + s / 5)) for s in stocks],
                    color=stocks,
                    colorscale="Turbo",
                    colorbar=dict(title="Stock"),
                    opacity=0.9,
                    line=dict(color="white", width=1),
                ),
            )
        ]
    )

    # Add camera frames so the user can play a gentle 3D rotation.
    frames = []
    for angle in range(0, 360, 15):
        import math
        radians = math.radians(angle)
        frames.append(
            go.Frame(
                name=str(angle),
                layout=go.Layout(
                    scene_camera=dict(
                        eye=dict(
                            x=1.7 * math.cos(radians),
                            y=1.7 * math.sin(radians),
                            z=1.0,
                        )
                    )
                ),
            )
        )
    fig.frames = frames

    fig.update_layout(
        height=560,
        margin=dict(l=0, r=0, t=25, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#E8EDF5"),
        scene=dict(
            xaxis=dict(title="Product", tickvals=list(range(len(names))),
                       ticktext=names, backgroundcolor="rgba(0,0,0,0)"),
            yaxis=dict(title="Units sold", backgroundcolor="rgba(0,0,0,0)"),
            zaxis=dict(title="Stock remaining", backgroundcolor="rgba(0,0,0,0)"),
            camera=dict(eye=dict(x=1.7, y=1.7, z=1.0)),
        ),
        updatemenus=[
            dict(
                type="buttons",
                showactive=False,
                x=0.02,
                y=1.08,
                buttons=[
                    dict(
                        label="▶ Rotate",
                        method="animate",
                        args=[None, {
                            "frame": {"duration": 120, "redraw": True},
                            "transition": {"duration": 0},
                            "fromcurrent": True,
                        }],
                    ),
                    dict(
                        label="Ⅱ Pause",
                        method="animate",
                        args=[[None], {
                            "frame": {"duration": 0, "redraw": False},
                            "mode": "immediate",
                            "transition": {"duration": 0},
                        }],
                    ),
                ],
            )
        ],
    )
    return fig

st.title("🛍️ Shop Sales & Inventory Dashboard")
st.caption("Interactive demonstration dashboard · Sample data · Currency: Malaysian Ringgit (RM)")

with st.sidebar:
    st.header("Dashboard controls")
    live_mode = st.toggle("Simulate live sales", value=True)
    st.caption("When enabled, a simulated sale may occur every 5 seconds.")
    if st.button("＋ Generate one sale now", use_container_width=True):
        make_sale()
        st.rerun()
    if st.button("↺ Reset demo data", use_container_width=True):
        for key in [
            "shop_products", "total_revenue", "units_sold",
            "transactions", "selected_product", "last_sale"
        ]:
            if key in st.session_state:
                del st.session_state[key]
        st.rerun()
    st.divider()
    st.caption("Demo only: no real shop, payment or inventory system is connected.")

@st.fragment(run_every="5s")
def dashboard():
    if live_mode:
        make_sale()

    products = st.session_state.shop_products
    total_stock = sum(p["stock"] for p in products)
    inventory_value = sum(p["stock"] * p["price"] for p in products)
    low_stock = sum(1 for p in products if 0 < p["stock"] <= 10)
    out_of_stock = sum(1 for p in products if p["stock"] == 0)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total sales revenue", f"RM {st.session_state.total_revenue:,.2f}")
    m2.metric("Units sold", f"{st.session_state.units_sold:,}")
    m3.metric("Items in stock", f"{total_stock:,}")
    m4.metric("Inventory value", f"RM {inventory_value:,.2f}")

    st.caption(
        f"Transactions: {st.session_state.transactions}  ·  "
        f"Low-stock products: {low_stock}  ·  Out of stock: {out_of_stock}"
    )
    st.divider()

    left, right = st.columns([1.65, 1])
    with left:
        st.subheader("3D product sales & inventory")
        st.plotly_chart(
            build_3d_chart(products),
            use_container_width=True,
            config={"displayModeBar": True},
        )
        st.caption(
            "Each point represents a product. The 3D axes show product, "
            "units sold and remaining stock. Use the Rotate button to animate."
        )

    with right:
        st.subheader("Select a product")
        st.write("Click a product button to inspect its details.")
        for start in range(0, len(products), 2):
            cols = st.columns(2)
            for offset, col in enumerate(cols):
                index = start + offset
                if index >= len(products):
                    continue
                product = products[index]
                with col:
                    label = f"{product['name']}"
                    if st.button(
                        label,
                        key=f"product_{index}",
                        use_container_width=True,
                        type=("primary" if st.session_state.selected_product == product["name"] else "secondary"),
                    ):
                        st.session_state.selected_product = product["name"]

        selected = next(
            p for p in products
            if p["name"] == st.session_state.selected_product
        )
        sold = PRODUCTS[
            next(i for i, p in enumerate(PRODUCTS) if p["name"] == selected["name"])
        ]["stock"] - selected["stock"]

        st.divider()
        st.markdown(f"### {selected['name']}")
        st.write(f"**Category:** {selected['category']}")
        st.write(f"**Selling price:** RM {selected['price']:.2f}")
        st.write(f"**Units sold:** {sold}")
        st.write(f"**Current inventory:** {selected['stock']}")
        st.write(f"**Stock status:** {stock_status(selected['stock'])}")
        st.progress(
            max(0.0, min(1.0, selected["stock"] / max(1, PRODUCTS[
                next(i for i, p in enumerate(PRODUCTS) if p["name"] == selected["name"])
            ]["stock"])))
        )

    st.divider()
    st.subheader("Inventory overview")
    inventory_df = pd.DataFrame([
        {
            "Product": p["name"],
            "Category": p["category"],
            "Price (RM)": p["price"],
            "Units sold": PRODUCTS[i]["stock"] - p["stock"],
            "Stock remaining": p["stock"],
            "Status": stock_status(p["stock"]),
        }
        for i, p in enumerate(products)
    ])
    st.dataframe(inventory_df, use_container_width=True, hide_index=True)

    st.caption(
        f"Latest simulated sale: {st.session_state.last_sale}  ·  "
        f"Last dashboard refresh: {datetime.now().strftime('%H:%M:%S')}"
    )

dashboard()
