import random
from datetime import datetime

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Virtual Shop Dashboard",
    page_icon="🏬",
    layout="wide",
)

# ---------------------------------------------------------
# 1. Sample product data
# ---------------------------------------------------------
STARTING_PRODUCTS = [
    {"name": "Coffee", "price": 12.50, "stock": 42, "emoji": "☕", "color": "#8b5a2b", "category": "Drinks"},
    {"name": "Tea", "price": 8.00, "stock": 35, "emoji": "🍵", "color": "#4b9b68", "category": "Drinks"},
    {"name": "Water Bottle", "price": 5.00, "stock": 60, "emoji": "🧴", "color": "#4c9bd6", "category": "Drinks"},
    {"name": "Sandwich", "price": 15.00, "stock": 18, "emoji": "🥪", "color": "#d8a44a", "category": "Food"},
    {"name": "Croissant", "price": 7.50, "stock": 24, "emoji": "🥐", "color": "#d99a35", "category": "Food"},
    {"name": "Chocolate Cake", "price": 18.00, "stock": 12, "emoji": "🍰", "color": "#9a5a43", "category": "Food"},
    {"name": "Notebook", "price": 6.50, "stock": 50, "emoji": "📓", "color": "#6f82bf", "category": "Stationery"},
    {"name": "Pen Set", "price": 9.00, "stock": 28, "emoji": "🖊️", "color": "#5a9a9a", "category": "Stationery"},
    {"name": "Tote Bag", "price": 22.00, "stock": 15, "emoji": "👜", "color": "#bd789d", "category": "Accessories"},
    {"name": "Travel Mug", "price": 25.00, "stock": 9, "emoji": "🥤", "color": "#bd7650", "category": "Accessories"},
]

if "products" not in st.session_state:
    st.session_state.products = [p.copy() for p in STARTING_PRODUCTS]
    st.session_state.revenue = 0.0
    st.session_state.units_sold = 0
    st.session_state.transactions = 0
    st.session_state.last_sale = "No sales yet"
    st.session_state.selected_product = "Coffee"
    st.session_state.sale_log = []

def process_sale(product_name=None):
    """Simulate a customer buying one to three units."""
    available = [p for p in st.session_state.products if p["stock"] > 0]
    if not available:
        st.session_state.last_sale = "No products available"
        return

    if product_name:
        product = next(
            (p for p in available if p["name"] == product_name), None
        )
        if product is None:
            return
    else:
        product = random.choice(available)

    quantity = random.randint(1, min(3, product["stock"]))
    product["stock"] -= quantity
    amount = quantity * product["price"]

    st.session_state.revenue += amount
    st.session_state.units_sold += quantity
    st.session_state.transactions += 1
    st.session_state.last_sale = (
        f"{quantity} × {product['name']} — RM {amount:,.2f}"
    )
    st.session_state.sale_log.insert(
        0,
        {
            "Time": datetime.now().strftime("%H:%M:%S"),
            "Product": product["name"],
            "Quantity": quantity,
            "Revenue (RM)": amount,
        },
    )
    st.session_state.sale_log = st.session_state.sale_log[:20]

def stock_status(stock):
    if stock == 0:
        return "Out of stock"
    if stock <= 10:
        return "Low stock"
    return "Healthy"

def make_store_scene():
    """Return the Three.js scene embedded in the Streamlit page."""
    products_json = [
        {
            "name": p["name"],
            "emoji": p["emoji"],
            "color": p["color"],
            "price": p["price"],
        }
        for p in STARTING_PRODUCTS
    ]
    import json
    products_data = json.dumps(products_json)

    return r"""
    <div id="shop3d-wrap">
      <div id="shop3d-top">
        <div>
          <div class="shop3d-title">VIRTUAL STORE</div>
          <div class="shop3d-subtitle">A miniature animated shopping experience</div>
        </div>
        <div class="shop3d-live"><span></span> CUSTOMER SIMULATION</div>
      </div>
      <div id="shop3d-scene">
        <div id="shop3d-status">Loading 3D shop…</div>
      </div>
      <div class="shop3d-legend">
        <span>🚪 Entrance</span>
        <span>🛍️ Product shelves</span>
        <span>🧾 Checkout</span>
        <span>🧍 Animated customers</span>
      </div>
      <div class="shop3d-hint">Drag to rotate · Scroll to zoom · Right-click to pan</div>
    </div>

    <style>
      #shop3d-wrap {
        background: linear-gradient(145deg,#101d2d,#172b3d);
        border: 1px solid #2a4054;
        border-radius: 16px;
        overflow: hidden;
        color: #f4f7fb;
        font-family: Arial, sans-serif;
      }
      #shop3d-top {
        display:flex; justify-content:space-between; align-items:center;
        padding:16px 20px 10px; gap:12px; flex-wrap:wrap;
      }
      .shop3d-title {font-size:17px;font-weight:800;letter-spacing:2px}
      .shop3d-subtitle {font-size:12px;color:#aab9c9;margin-top:4px}
      .shop3d-live {
        font-size:10px;letter-spacing:1px;color:#a9e8c2;
        border:1px solid #386b58;border-radius:30px;padding:7px 10px;
      }
      .shop3d-live span {
        display:inline-block;width:7px;height:7px;border-radius:50%;
        background:#43d68b;margin-right:6px;box-shadow:0 0 9px #43d68b;
      }
      #shop3d-scene {height:570px;width:100%;position:relative}
      #shop3d-scene canvas {display:block;width:100%;height:100%}
      .shop3d-legend {
        display:flex;gap:18px;flex-wrap:wrap;padding:10px 18px;
        border-top:1px solid #2a4054;color:#c8d5e2;font-size:11px;
      }
      .shop3d-hint {padding:0 18px 14px;color:#8295a9;font-size:10px}
    </style>

    <style>
      #shop3d-status {
        position:absolute; inset:0; display:flex; align-items:center;
        justify-content:center; padding:24px; text-align:center;
        color:#eaf2fa; font:14px Arial; background:#172b3d;
        z-index:2;
      }
      #shop3d-status.error { color:#ffd0c9; line-height:1.6; }
    </style>
    <script>
    (() => {
      const host = document.getElementById("shop3d-scene");
      const status = document.getElementById("shop3d-status");
      if (!host) return;

      function showError(message) {
        if (status) {
          status.className = "error";
          status.innerHTML = message;
          status.style.display = "flex";
        }
      }

      function loadScript(urls, index, callback) {
        if (index >= urls.length) {
          showError(
            "The 3D library could not be downloaded.<br><br>" +
            "Please check your internet connection, firewall or browser content blocker, " +
            "then refresh this page."
          );
          return;
        }
        const script = document.createElement("script");
        script.src = urls[index];
        script.onload = callback;
        script.onerror = () => loadScript(urls, index + 1, callback);
        document.head.appendChild(script);
      }

      function startShop() {
        if (!window.THREE) {
          showError("Three.js loaded incorrectly. Please refresh the page.");
          return;
        }
        if (!THREE.OrbitControls) {
          showError("The 3D camera controls could not load. Please refresh the page.");
          return;
        }
        if (status) status.style.display = "none";

      const productList = __PRODUCTS__;
      const scene = new THREE.Scene();
      scene.background = new THREE.Color(0x172b3d);
      scene.fog = new THREE.Fog(0x172b3d, 18, 34);

      const camera = new THREE.PerspectiveCamera(42, host.clientWidth / host.clientHeight, 0.1, 100);
      camera.position.set(11, 12, 15);

      const renderer = new THREE.WebGLRenderer({antialias:true, alpha:false});
      renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
      renderer.setSize(host.clientWidth, host.clientHeight);
      renderer.shadowMap.enabled = true;
      renderer.shadowMap.type = THREE.PCFSoftShadowMap;
      renderer.outputEncoding = THREE.sRGBEncoding;
      host.appendChild(renderer.domElement);

      const controls = new THREE.OrbitControls(camera, renderer.domElement);
      controls.target.set(0, 1.2, 0);
      controls.enableDamping = true;
      controls.maxPolarAngle = Math.PI * 0.49;
      controls.minDistance = 9;
      controls.maxDistance = 25;

      scene.add(new THREE.HemisphereLight(0xddeeff, 0x647080, 1.15));
      const sun = new THREE.DirectionalLight(0xffffff, 1.2);
      sun.position.set(-6, 13, 8);
      sun.castShadow = true;
      sun.shadow.mapSize.set(2048,2048);
      scene.add(sun);

      const mat = (color, roughness=0.8) =>
        new THREE.MeshStandardMaterial({color, roughness});

      function box(w,h,d,color,x,y,z, cast=true) {
        const mesh = new THREE.Mesh(new THREE.BoxGeometry(w,h,d), mat(color));
        mesh.position.set(x,y,z);
        mesh.castShadow = cast;
        mesh.receiveShadow = true;
        scene.add(mesh);
        return mesh;
      }

      // Floor and cutaway walls.
      box(15,0.35,12,0xb7c4c8,0,-0.2,0);
      box(15,0.22,0.25,0x30495a,0,0.05,-6);
      box(0.25,3.4,12,0x536b7a,-7.5,1.6,0);
      box(15,0.22,0.25,0x536b7a,0,3.25,-6);

      // Shop front sign.
      box(5.2,0.8,0.22,0x173b4d,0,3.15,-5.82);
      const signCanvas = document.createElement("canvas");
      signCanvas.width=512; signCanvas.height=128;
      const ctx=signCanvas.getContext("2d");
      ctx.fillStyle="#173b4d"; ctx.fillRect(0,0,512,128);
      ctx.fillStyle="#ffffff"; ctx.font="bold 52px Arial";
      ctx.textAlign="center"; ctx.fillText("THE LITTLE SHOP",256,82);
      const signTexture = new THREE.CanvasTexture(signCanvas);
      const sign = new THREE.Mesh(
        new THREE.PlaneGeometry(4.9,0.65),
        new THREE.MeshBasicMaterial({map:signTexture})
      );
      sign.position.set(0,3.16,-5.69); scene.add(sign);

      // Entrance opening and welcome mat.
      box(2.6,0.08,1.3,0x3d5967,0,0.02,5.0);
      box(2.3,0.05,1.1,0x4c8a78,0,0.08,5.0);
      // Door frames.
      box(0.12,2.5,0.12,0xe3e8e8,-1.35,1.25,5.6);
      box(0.12,2.5,0.12,0xe3e8e8,1.35,1.25,5.6);
      box(2.8,0.12,0.12,0xe3e8e8,0,2.5,5.6);

      // Ceiling lights.
      for (let x of [-4,0,4]) {
        const lamp = new THREE.Mesh(
          new THREE.BoxGeometry(1.3,0.08,0.35),
          new THREE.MeshStandardMaterial({color:0xfff1c2,emissive:0x5a4820})
        );
        lamp.position.set(x,3.0,-1);
        scene.add(lamp);
      }

      // Shelves with ten distinct products.
      const shelfPositions = [
        [-4.8,-2.5],[-1.7,-2.5],[1.7,-2.5],[4.8,-2.5],
        [-4.8,1.0],[-1.7,1.0],[1.7,1.0],[4.8,1.0],
        [-3.2,3.0],[3.2,3.0]
      ];

      function makeProduct(index, item) {
        const [x,z] = shelfPositions[index];
        // Shelf base, backboard and two levels.
        box(2.1,0.18,0.9,0x76533c,x,0.65,z);
        box(2.1,0.18,0.9,0x76533c,x,1.75,z);
        box(2.1,1.25,0.12,0xb18a65,x,1.15,z-0.43);
        // Product package.
        const geometry = new THREE.BoxGeometry(0.72,0.82,0.55);
        const material = new THREE.MeshStandardMaterial({
          color:item.color, roughness:0.55
        });
        const product = new THREE.Mesh(geometry,material);
        product.position.set(x,1.25,z);
        product.castShadow=true;
        product.userData={name:item.name,price:item.price};
        scene.add(product);
        // Coloured top label.
        const tag = new THREE.Mesh(
          new THREE.BoxGeometry(0.74,0.16,0.58),
          mat(0xf1dcae)
        );
        tag.position.set(x,1.75,z);
        scene.add(tag);
        // Tiny shelf label.
        const labelCanvas=document.createElement("canvas");
        labelCanvas.width=256;labelCanvas.height=64;
        const lctx=labelCanvas.getContext("2d");
        lctx.fillStyle="#fff";lctx.fillRect(0,0,256,64);
        lctx.fillStyle="#203344";lctx.font="bold 25px Arial";
        lctx.textAlign="center";lctx.fillText(item.name,128,42);
        const label=new THREE.Mesh(
          new THREE.PlaneGeometry(1.65,0.38),
          new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(labelCanvas), side:THREE.DoubleSide})
        );
        label.position.set(x,0.43,z+0.47);
        scene.add(label);
      }

      productList.forEach(makeProduct);

      // Checkout counter and terminal.
      box(3.0,1.05,1.0,0x285c59,4.8,0.55,4.1);
      box(3.1,0.12,1.08,0x9c7655,4.8,1.12,4.1);
      box(0.55,0.55,0.42,0x182d3c,4.1,1.45,3.95);
      box(0.7,0.08,0.5,0x67c6b1,4.1,1.75,3.95);

      // Potted plants.
      function plant(x,z) {
        const pot = new THREE.Mesh(new THREE.CylinderGeometry(0.25,0.3,0.45,8),mat(0xc47b52));
        pot.position.set(x,0.25,z);scene.add(pot);
        const leaves = new THREE.Mesh(new THREE.IcosahedronGeometry(0.48,1),mat(0x3b9567));
        leaves.position.set(x,0.85,z);leaves.scale.y=1.2;scene.add(leaves);
      }
      plant(-6.2,4.3); plant(6.3,-4.8);

      // Customer characters built from simple 3D shapes.
      const customers = [];
      const skinColors=[0xd8a17c,0x8e5d43,0xf0c6a0,0xb87956];
      const shirtColors=[0x4c91c6,0xd56c57,0x65a77b,0x8d72b8,0xd0a13d];

      function makeCustomer() {
        const group=new THREE.Group();
        const skin=mat(skinColors[Math.floor(Math.random()*skinColors.length)]);
        const shirt=mat(shirtColors[Math.floor(Math.random()*shirtColors.length)]);
        const trousers=mat(0x35445a);
        const shoes=mat(0x252a31);

        const body=new THREE.Mesh(new THREE.CylinderGeometry(0.25,0.32,0.82,8),shirt);
        body.position.y=1.05;body.castShadow=true;group.add(body);

        const head=new THREE.Mesh(new THREE.SphereGeometry(0.25,12,12),skin);
        head.position.y=1.72;head.castShadow=true;group.add(head);

        const hair=new THREE.Mesh(new THREE.SphereGeometry(0.255,12,8,0,Math.PI*2,0,Math.PI*0.55),mat(0x382b27));
        hair.position.y=1.82;group.add(hair);

        const legs=[];
        for(let side of [-1,1]) {
          const legPivot=new THREE.Group();
          legPivot.position.set(side*0.14,0.68,0);
          const leg=new THREE.Mesh(new THREE.BoxGeometry(0.16,0.62,0.18),trousers);
          leg.position.y=-0.3;leg.castShadow=true;legPivot.add(leg);
          const shoe=new THREE.Mesh(new THREE.BoxGeometry(0.19,0.12,0.3),shoes);
          shoe.position.set(0,-0.59,0.06);legPivot.add(shoe);
          group.add(legPivot);legs.push(legPivot);
        }

        const armPivots=[];
        for(let side of [-1,1]) {
          const arm=new THREE.Group();
          arm.position.set(side*0.3,1.34,0);
          const limb=new THREE.Mesh(new THREE.BoxGeometry(0.13,0.58,0.14),skin);
          limb.position.y=-0.27;arm.add(limb);
          group.add(arm);armPivots.push(arm);
        }

        // Small shopping basket.
        const basket=new THREE.Mesh(new THREE.BoxGeometry(0.38,0.25,0.3),mat(0xe3ad45));
        basket.position.set(0.42,1.0,0.05);group.add(basket);

        scene.add(group);
        return {group,legs,armPivots,phase:Math.random()*6.28,
                progress:Math.random()*0.8, speed:0.10+Math.random()*0.04,
                route:Math.random()>0.5?0:1};
      }

      function routePoint(progress, route) {
        // Entrance -> aisle -> product shelves -> checkout -> exit.
        const paths=[
          [[0,0,6.2],[0,0,3.8],[-2.8,0,2.2],[-3.8,0,-1.5],[0,0,-1.5],[3.2,0,2.1],[4.8,0,4.7],[0,0,6.2]],
          [[0,0,6.2],[0,0,3.5],[2.8,0,2.0],[3.8,0,-1.5],[1.0,0,-1.7],[3.2,0,2.1],[4.8,0,4.7],[0,0,6.2]]
        ];
        const path=paths[route];
        const scaled=progress*(path.length-1);
        const index=Math.min(path.length-2,Math.floor(scaled));
        const t=scaled-index;
        const a=path[index],b=path[index+1];
        return new THREE.Vector3(
          a[0]+(b[0]-a[0])*t,
          0,
          a[2]+(b[2]-a[2])*t
        );
      }

      for(let i=0;i<5;i++) customers.push(makeCustomer());

      // Floating "WELCOME" sign near the entrance.
      const welcomeCanvas=document.createElement("canvas");
      welcomeCanvas.width=256;welcomeCanvas.height=80;
      const wctx=welcomeCanvas.getContext("2d");
      wctx.fillStyle="#173b4d";wctx.fillRect(0,0,256,80);
      wctx.fillStyle="#fff";wctx.font="bold 32px Arial";
      wctx.textAlign="center";wctx.fillText("WELCOME",128,51);
      const welcome=new THREE.Mesh(
        new THREE.PlaneGeometry(1.7,0.53),
        new THREE.MeshBasicMaterial({map:new THREE.CanvasTexture(welcomeCanvas),side:THREE.DoubleSide})
      );
      welcome.position.set(-2.6,2.1,5.5);scene.add(welcome);

      const clock=new THREE.Clock();
      function animate() {
        requestAnimationFrame(animate);
        const delta=Math.min(clock.getDelta(),0.04);
        const elapsed=clock.elapsedTime;

        customers.forEach((customer,i)=>{
          customer.progress += delta*customer.speed;
          if(customer.progress>1) {
            customer.progress=0;
            customer.route=Math.random()>0.5?0:1;
          }
          const pos=routePoint(customer.progress,customer.route);
          const next=routePoint(Math.min(customer.progress+0.01,1),customer.route);
          customer.group.position.set(pos.x,0,pos.z);
          customer.group.rotation.y=Math.atan2(next.x-pos.x,next.z-pos.z);
          const swing=Math.sin(elapsed*7+customer.phase)*0.55;
          customer.legs[0].rotation.x=swing;
          customer.legs[1].rotation.x=-swing;
          customer.armPivots[0].rotation.x=-swing*0.5;
          customer.armPivots[1].rotation.x=swing*0.5;
          customer.group.position.y=Math.abs(Math.sin(elapsed*7+customer.phase))*0.035;
        });

        controls.update();
        renderer.render(scene,camera);
      }
      animate();

      const resizeObserver=new ResizeObserver(()=>{
        const w=host.clientWidth,h=host.clientHeight;
        camera.aspect=w/h;camera.updateProjectionMatrix();
        renderer.setSize(w,h);
      });
      resizeObserver.observe(host);
      } // end startShop

      // Load Three.js first, then OrbitControls. Try jsDelivr, then cdnjs/unpkg.
      loadScript(
        [
          "https://cdn.jsdelivr.net/npm/three@0.128.0/build/three.min.js",
          "https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"
        ],
        0,
        () => {
          loadScript(
            [
              "https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js",
              "https://unpkg.com/three@0.128.0/examples/js/controls/OrbitControls.js"
            ],
            0,
            startShop
          );
        }
      );
    })();
    </script>
    """.replace("__PRODUCTS__", products_data)

st.title("🏬 Virtual Shop — Sales & Inventory")
st.caption("A miniature 3D retail store with animated customer movement and simulated purchases · Currency: RM")

with st.sidebar:
    st.header("Shop controls")
    live_mode = st.toggle("Enable simulated sales", value=True)
    st.caption("When enabled, a simulated purchase is recorded every 5 seconds.")
    if st.button("＋ Simulate one purchase", use_container_width=True):
        process_sale()
        st.rerun()
    if st.button("↺ Reset shop data", use_container_width=True):
        for key in [
            "products", "revenue", "units_sold", "transactions",
            "last_sale", "selected_product", "sale_log"
        ]:
            st.session_state.pop(key, None)
        st.rerun()
    st.divider()
    st.caption("The 3D customers are animated visual characters. Sales and stock updates are simulated in Python.")

# The 3D shop scene is a browser-side Three.js animation.
st.subheader("Explore the virtual shop")
components.html(make_store_scene(), height=730, scrolling=False)

@st.fragment(run_every="5s")
def live_metrics():
    if live_mode:
        process_sale()

    products = st.session_state.products
    total_stock = sum(p["stock"] for p in products)
    inventory_value = sum(p["stock"] * p["price"] for p in products)
    low_stock = sum(1 for p in products if 0 < p["stock"] <= 10)
    out_of_stock = sum(1 for p in products if p["stock"] == 0)

    a,b,c,d = st.columns(4)
    a.metric("Sales revenue", f"RM {st.session_state.revenue:,.2f}")
    b.metric("Units sold", f"{st.session_state.units_sold:,}")
    c.metric("Remaining stock", f"{total_stock:,}")
    d.metric("Inventory value", f"RM {inventory_value:,.2f}")

    st.caption(
        f"Transactions: {st.session_state.transactions}  ·  "
        f"Low-stock products: {low_stock}  ·  Out of stock: {out_of_stock}"
    )
    st.divider()

    left,right=st.columns([1,1])
    with left:
        st.subheader("Product selection")
        for i in range(0,len(products),2):
            cols=st.columns(2)
            for j,col in enumerate(cols):
                idx=i+j
                if idx>=len(products):
                    continue
                p=products[idx]
                with col:
                    if st.button(
                        f"{p['emoji']}  {p['name']}",
                        key=f"select_{idx}",
                        use_container_width=True,
                        type="primary" if st.session_state.selected_product==p["name"] else "secondary",
                    ):
                        st.session_state.selected_product=p["name"]

    with right:
        selected=next(p for p in products if p["name"]==st.session_state.selected_product)
        original=next(p for p in STARTING_PRODUCTS if p["name"]==selected["name"])
        sold=original["stock"]-selected["stock"]
        st.subheader(f"{selected['emoji']} {selected['name']}")
        st.write(f"**Category:** {selected.get('category','Retail')}")
        st.write(f"**Selling price:** RM {selected['price']:.2f}")
        st.write(f"**Units sold:** {sold}")
        st.write(f"**Current stock:** {selected['stock']}")
        st.write(f"**Stock status:** {stock_status(selected['stock'])}")
        st.progress(selected["stock"]/original["stock"])

    st.divider()
    st.subheader("Inventory report")
    inventory_df=pd.DataFrame([
        {
            "Product":p["name"],
            "Price (RM)":p["price"],
            "Units sold":STARTING_PRODUCTS[i]["stock"]-p["stock"],
            "Stock remaining":p["stock"],
            "Status":stock_status(p["stock"]),
        }
        for i,p in enumerate(products)
    ])
    st.dataframe(inventory_df,use_container_width=True,hide_index=True)

    st.subheader("Latest simulated purchases")
    if st.session_state.sale_log:
        st.dataframe(pd.DataFrame(st.session_state.sale_log),use_container_width=True,hide_index=True)
    else:
        st.info("No purchases recorded yet.")

    st.caption(
        f"Latest sale: {st.session_state.last_sale}  ·  "
        f"Dashboard updated: {datetime.now().strftime('%H:%M:%S')}"
    )

live_metrics()
