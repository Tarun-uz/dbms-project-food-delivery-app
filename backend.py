from flask import Flask, jsonify, request
from flask_mysqldb import MySQL
from flask_cors import CORS
import MySQLdb.cursors

app = Flask(__name__)
CORS(app)

app.config['MYSQL_HOST']        = 'localhost'
app.config['MYSQL_USER']        = 'root'
app.config['MYSQL_PASSWORD']    = 'root'
app.config['MYSQL_DB']          = 'food_ordering'
app.config['MYSQL_CURSORCLASS'] = 'DictCursor'   # ← KEY FIX: returns dicts, not tuples

mysql = MySQL(app)

# ─── helper ────────────────────────────────────────────────────────────────
def get_cursor():
    return mysql.connection.cursor()

# ====================================================
# EMBEDDED HTML
# ====================================================
HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>🍕 Online Food Ordering System</title>
<style>
  *{margin:0;padding:0;box-sizing:border-box;font-family:Arial,sans-serif}
  body{background:#f5f5f5}
  header{background:#ff5722;color:#fff;padding:20px;text-align:center}
  nav{display:flex;background:#bf360c;justify-content:center;gap:5px;flex-wrap:wrap;padding:8px}
  nav button{padding:8px 18px;border:none;border-radius:20px;cursor:pointer;background:#fff;color:#bf360c;font-weight:bold;font-size:13px}
  nav button.active{background:#ff5722;color:#fff}
  .panel{display:none}.panel.active{display:block}
  .container{padding:20px;max-width:1200px;margin:0 auto}
  h2{margin:20px 0 15px;color:#333}
  .food-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:20px}
  .card{background:#fff;padding:15px;border-radius:10px;box-shadow:0 2px 6px rgba(0,0,0,.15)}
  .card h3{margin-bottom:8px;color:#222}
  .card p{margin:4px 0;color:#555;font-size:14px}
  .badge{display:inline-block;padding:2px 8px;border-radius:10px;font-size:11px;font-weight:bold;margin-left:6px}
  .badge-green{background:#c8f7c5;color:#2e7d32}
  .badge-red{background:#ffcdd2;color:#c62828}
  .badge-orange{background:#ffe0b2;color:#e65100}
  button{padding:9px 14px;border:none;border-radius:5px;background:#ff5722;color:#fff;cursor:pointer;font-size:13px;margin:3px}
  button:hover{background:#e64a19}
  .btn-grey{background:#757575}.btn-grey:hover{background:#424242}
  .btn-blue{background:#1565c0}.btn-blue:hover{background:#0d47a1}
  .btn-green{background:#2e7d32}.btn-green:hover{background:#1b5e20}
  .btn-red{background:#c62828}.btn-red:hover{background:#8e0000}
  table{width:100%;border-collapse:collapse;background:#fff;margin-top:15px;border-radius:10px;overflow:hidden;box-shadow:0 2px 5px rgba(0,0,0,.1)}
  th,td{border:1px solid #ddd;padding:11px;text-align:center;font-size:13px}
  th{background:#ff5722;color:#fff}
  tr:nth-child(even){background:#fafafa}
  .best{background:#c8f7c5;font-weight:bold}
  .cart{margin-top:30px}
  ul{list-style:none}
  li{background:#fff;margin:8px 0;padding:12px 15px;border-radius:5px;box-shadow:0 1px 3px rgba(0,0,0,.08);display:flex;justify-content:space-between;align-items:center;font-size:14px}
  .empty-cart{color:#aaa;font-style:italic;text-align:center;display:block}
  .summary{background:#fff;padding:20px;border-radius:10px;margin-top:15px;box-shadow:0 2px 5px rgba(0,0,0,.1)}
  select,input[type=text],input[type=email],input[type=tel],input[type=number]{padding:9px;width:100%;max-width:280px;border-radius:5px;border:1px solid #ddd;font-size:13px;margin-top:5px}
  .msg{padding:14px;border-radius:8px;margin-top:15px;font-weight:bold;display:none}
  .msg-success{background:#c8f7c5;color:#2e7d32}
  .msg-error{background:#ffcdd2;color:#c62828}
  .debug-box{background:#fff3cd;border:1px solid #ffc107;padding:12px;border-radius:8px;font-size:12px;font-family:monospace;white-space:pre-wrap;margin-top:8px}
  .loading{text-align:center;padding:30px;color:#888}
  .form-group{margin-bottom:14px}
  .form-group label{font-size:13px;font-weight:bold;color:#444}
  .tracking-bar{display:flex;justify-content:space-between;margin:20px 0;position:relative}
  .tracking-bar::before{content:'';position:absolute;top:18px;left:0;right:0;height:4px;background:#ddd;z-index:0}
  .step{text-align:center;flex:1;position:relative;z-index:1}
  .step-circle{width:38px;height:38px;border-radius:50%;background:#ddd;display:flex;align-items:center;justify-content:center;margin:0 auto 6px;font-size:16px}
  .step.done .step-circle{background:#4caf50;color:#fff}
  .step.active .step-circle{background:#ff5722;color:#fff}
  .step-label{font-size:11px;color:#666}
  .step.done .step-label,.step.active .step-label{font-weight:bold;color:#333}
  hr{border:none;border-top:2px dashed #ddd;margin:25px 0}
</style>
</head>
<body>
<header>
  <h1>🍔 Online Food Ordering &amp; Delivery System</h1>
  <p style="margin-top:6px;opacity:.85;font-size:14px">Browse · Order · Track · Manage</p>
</header>
<nav>
  <button class="active" onclick="showPanel('customer',this)">🛒 Customer</button>
  <button onclick="showPanel('compare',this)">💰 Price Compare</button>
  <button onclick="showPanel('track',this)">🚚 Track Order</button>
  <button onclick="showPanel('admin',this)">⚙️ Admin Panel</button>
  <button onclick="showPanel('delivery',this)">🛵 Delivery</button>
</nav>

<!-- CUSTOMER PANEL -->
<div id="panel-customer" class="panel active">
<div class="container">
  <h2>👤 Your Profile</h2>
  <div style="background:#fff;padding:15px;border-radius:10px;box-shadow:0 2px 5px rgba(0,0,0,.1)">
    <div class="form-group">
      <label>Select Customer</label><br>
      <select id="customerSelect" onchange="onCustomerChange()">
        <option value="">-- Loading... --</option>
      </select>
    </div>
    <p id="customerInfo" style="color:#555;font-size:13px;margin-top:8px"></p>
  </div>

  <h2>🍽️ Food Menu</h2>
  <div id="debugBox"></div>
  <div class="food-grid" id="foodContainer"><div class="loading">Loading menu…</div></div>

  <div class="cart">
    <h2>🛒 Cart</h2>
    <ul id="cartList"><li class="empty-cart">Your cart is empty</li></ul>
    <div class="summary">
      <h3>Total: ₹<span id="total">0.00</span></h3>
      <div style="margin-top:14px">
        <div class="form-group">
          <label>Payment Method</label><br>
          <select id="paymentMethod">
            <option value="Card">💳 Card</option>
            <option value="UPI">📱 UPI</option>
            <option value="Cash">💵 Cash on Delivery</option>
          </select>
        </div>
        <button onclick="checkout()">✅ Place Order</button>
        <button class="btn-grey" onclick="clearCart()">🗑️ Clear Cart</button>
      </div>
    </div>
    <div class="msg msg-success" id="successMessage"></div>
    <div class="msg msg-error"   id="errorMessage"></div>
  </div>
</div>
</div>

<!-- PRICE COMPARE PANEL -->
<div id="panel-compare" class="panel">
<div class="container">
  <h2>💰 Price Comparison</h2>
  <p style="color:#888;margin-bottom:10px">Select a food item to compare prices.</p>
  <select id="compareSelect" onchange="comparePrice(this.value)">
    <option value="">-- Select a food item --</option>
  </select>
  <table>
    <thead><tr><th>Delivery App</th><th>Price (₹)</th><th>Action</th></tr></thead>
    <tbody id="comparisonTable">
      <tr><td colspan="3" style="color:#aaa;font-style:italic">Select an item above</td></tr>
    </tbody>
  </table>
</div>
</div>

<!-- TRACK ORDER PANEL -->
<div id="panel-track" class="panel">
<div class="container">
  <h2>🚚 Track Your Order</h2>
  <div style="display:flex;gap:10px;align-items:flex-end;flex-wrap:wrap">
    <div class="form-group">
      <label>Order ID</label><br>
      <input type="number" id="trackOrderID" placeholder="Enter Order ID" style="width:180px">
    </div>
    <button onclick="trackOrder()">🔍 Track</button>
  </div>
  <div id="trackResult" style="margin-top:20px"></div>
</div>
</div>

<!-- ADMIN PANEL -->
<div id="panel-admin" class="panel">
<div class="container">
  <h2>📋 Menu Management</h2>
  <div style="background:#fff;padding:18px;border-radius:10px;box-shadow:0 2px 5px rgba(0,0,0,.1)">
    <div style="display:flex;flex-wrap:wrap;gap:12px">
      <div class="form-group">
        <label>Restaurant</label><br>
        <select id="adminRestaurantID">
          <option value="1">Spice Garden</option>
          <option value="2">Pizza Hub</option>
          <option value="3">Wok Express</option>
        </select>
      </div>
      <div class="form-group"><label>Food Name</label><br><input type="text" id="adminFoodName" placeholder="e.g. Veg Biryani"></div>
      <div class="form-group"><label>Category</label><br><input type="text" id="adminFoodCategory" placeholder="e.g. Main Course"></div>
      <div class="form-group"><label>Price (₹)</label><br><input type="number" id="adminFoodPrice" placeholder="e.g. 250"></div>
      <div class="form-group"><label>Stock</label><br><input type="number" id="adminFoodStock" placeholder="e.g. 100"></div>
    </div>
    <button class="btn-green" onclick="adminAddFood()">➕ Add Food Item</button>
  </div>
  <div id="adminFoodMsg" class="msg"></div>

  <h2 style="margin-top:25px">📦 All Food Items</h2>
  <button onclick="adminLoadFoods()" class="btn-blue">🔄 Refresh</button>
  <table>
    <thead><tr><th>ID</th><th>Name</th><th>Restaurant</th><th>Category</th><th>Price</th><th>Stock</th><th>Available</th><th>Actions</th></tr></thead>
    <tbody id="adminFoodTable"><tr><td colspan="8">Click Refresh to load</td></tr></tbody>
  </table>

  <hr>

  <h2>📑 All Orders</h2>
  <button onclick="adminLoadOrders()" class="btn-blue">🔄 Refresh Orders</button>
  <table>
    <thead><tr><th>ID</th><th>Customer</th><th>Restaurant</th><th>Amount</th><th>Status</th><th>Payment</th><th>Date</th><th>Update</th></tr></thead>
    <tbody id="adminOrderTable"><tr><td colspan="8">Click Refresh to load</td></tr></tbody>
  </table>

  <hr>

  <h2>👥 Customer Management</h2>
  <div style="background:#fff;padding:18px;border-radius:10px;box-shadow:0 2px 5px rgba(0,0,0,.1)">
    <div style="display:flex;flex-wrap:wrap;gap:12px">
      <div class="form-group"><label>Name</label><br><input type="text"  id="newCustName"    placeholder="Full Name"></div>
      <div class="form-group"><label>Email</label><br><input type="email" id="newCustEmail"   placeholder="email@example.com"></div>
      <div class="form-group"><label>Phone</label><br><input type="tel"   id="newCustPhone"   placeholder="10-digit phone"></div>
      <div class="form-group"><label>Address</label><br><input type="text" id="newCustAddress" placeholder="Full Address"></div>
    </div>
    <button class="btn-green" onclick="adminAddCustomer()">➕ Add Customer</button>
  </div>
  <div id="adminCustMsg" class="msg"></div>
  <button onclick="adminLoadCustomers()" class="btn-blue" style="margin-top:15px">🔄 Load Customers</button>
  <table>
    <thead><tr><th>ID</th><th>Name</th><th>Email</th><th>Phone</th><th>Address</th><th>Joined</th></tr></thead>
    <tbody id="adminCustTable"><tr><td colspan="6">Click Load to view</td></tr></tbody>
  </table>
</div>
</div>

<!-- DELIVERY PANEL -->
<div id="panel-delivery" class="panel">
<div class="container">
  <h2>🛵 Delivery Management</h2>
  <div style="display:flex;gap:12px;flex-wrap:wrap;margin-bottom:15px">
    <div class="form-group"><label>Order ID</label><br><input type="number" id="delOrderID" placeholder="Order ID" style="width:150px"></div>
    <div class="form-group"><label>Agent</label><br><select id="delAgentID"><option value="">-- Select Agent --</option></select></div>
    <div style="align-self:flex-end"><button class="btn-green" onclick="assignAgent()">📌 Assign Agent</button></div>
  </div>
  <div id="delMsg" class="msg"></div>
  <button onclick="loadDeliveries()" class="btn-blue">🔄 Load All Deliveries</button>
  <table>
    <thead><tr><th>Del. ID</th><th>Order ID</th><th>Agent</th><th>Status</th><th>Est. Min</th><th>Assigned At</th><th>Delivered At</th><th>Update</th></tr></thead>
    <tbody id="deliveryTable"><tr><td colspan="8">Click Load to view</td></tr></tbody>
  </table>
</div>
</div>

<script>
const BASE = 'http://127.0.0.1:5000';
let cart = [], cartTotal = 0, selectedCustomerID = 1;

// ── Panel nav ──────────────────────────────────
function showPanel(name, btn) {
  document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('nav button').forEach(b => b.classList.remove('active'));
  document.getElementById('panel-' + name).classList.add('active');
  if (btn) btn.classList.add('active');
  if (name === 'customer') { loadFoods(); loadCustomersForSelect(); }
  if (name === 'compare')  { loadFoodsForCompare(); }
  if (name === 'delivery') { loadDeliveries(); loadAgents(); }
}

// ── Customers dropdown ─────────────────────────
async function loadCustomersForSelect() {
  try {
    const res  = await fetch(BASE + '/customers');
    const data = await res.json();
    if (data.error) { console.error(data.error); return; }
    const sel = document.getElementById('customerSelect');
    sel.innerHTML = data.map(c =>
      `<option value="${c.CustomerID}">${c.CustomerID}. ${c.Name}</option>`
    ).join('');
    selectedCustomerID = data[0]?.CustomerID || 1;
    onCustomerChange();
  } catch(e) { console.error('loadCustomers:', e); }
}
function onCustomerChange() {
  const sel = document.getElementById('customerSelect');
  selectedCustomerID = sel.value;
  fetch(BASE + '/customers').then(r => r.json()).then(list => {
    const c = list.find(x => x.CustomerID == selectedCustomerID);
    if (c) document.getElementById('customerInfo').innerHTML =
      `📧 ${c.Email} &nbsp;|&nbsp; 📞 ${c.Phone} &nbsp;|&nbsp; 📍 ${c.Address}`;
  });
}

// ── Load Foods ─────────────────────────────────
async function loadFoods() {
  const box = document.getElementById('debugBox');
  const fc  = document.getElementById('foodContainer');
  fc.innerHTML = '<div class="loading">Loading menu…</div>';
  try {
    const res  = await fetch(BASE + '/foods');
    const text = await res.text();
    let foods;
    try { foods = JSON.parse(text); }
    catch(e) {
      box.innerHTML = `<div class="debug-box">⚠️ Server returned non-JSON:\\n${text}</div>`;
      fc.innerHTML = ''; return;
    }
    if (foods.error) {
      box.innerHTML = `<div class="debug-box">⚠️ DB error: ${foods.error}</div>`;
      fc.innerHTML = ''; return;
    }
    if (!foods.length) {
      box.innerHTML = '<div class="debug-box">⚠️ No food items found. Did you run food_ordering.sql?</div>';
      fc.innerHTML = ''; return;
    }
    box.innerHTML = '';
    fc.innerHTML = foods.map(f => `
      <div class="card">
        <h3>${f.Name}</h3>
        <p><b>Restaurant:</b> ${f.Restaurant}</p>
        <p><b>Category:</b>   ${f.Category}</p>
        <p><b>Price:</b>      ₹${parseFloat(f.Price).toFixed(2)}</p>
        <p><b>Stock:</b>      ${f.Stock}
          <span class="badge ${f.Stock > 10 ? 'badge-green' : 'badge-red'}">${f.Stock > 10 ? 'In Stock' : 'Low'}</span>
        </p>
        <button onclick="addToCart(${f.FoodItemID},'${f.Name.replace(/'/g,"\\'")}',${f.Price},${f.RestaurantID||1})">🛒 Add To Cart</button>
      </div>`).join('');
  } catch(e) {
    box.innerHTML = `<div class="debug-box">⚠️ Fetch failed: ${e.message}\\nMake sure Flask is running on port 5000.</div>`;
    fc.innerHTML = '';
  }
}

// ── Cart ───────────────────────────────────────
function addToCart(id, name, price, rid) {
  price = parseFloat(price);
  const ex = cart.find(i => i.id === id);
  if (ex) { ex.qty++; ex.subtotal = parseFloat((ex.subtotal + price).toFixed(2)); }
  else cart.push({ id, name, price, qty: 1, subtotal: price, rid });
  cartTotal = parseFloat((cartTotal + price).toFixed(2));
  updateCart();
  showMsg('successMessage', `${name} added to cart!`, true);
}
function removeFromCart(i) {
  cartTotal = parseFloat((cartTotal - cart[i].subtotal).toFixed(2));
  if (cartTotal < 0) cartTotal = 0;
  cart.splice(i, 1); updateCart();
}
function clearCart() { cart = []; cartTotal = 0; updateCart(); }
function updateCart() {
  document.getElementById('cartList').innerHTML = cart.length
    ? cart.map((item, i) => `
        <li>
          <span>${item.name} × ${item.qty} — ₹${item.subtotal.toFixed(2)}</span>
          <button class="btn-red" style="padding:4px 9px;font-size:12px" onclick="removeFromCart(${i})">Remove</button>
        </li>`).join('')
    : '<li class="empty-cart">Your cart is empty</li>';
  document.getElementById('total').innerText = cartTotal.toFixed(2);
}

// ── Checkout ───────────────────────────────────
async function checkout() {
  if (!cart.length)          { alert('Cart is empty!'); return; }
  if (!selectedCustomerID)   { alert('Please select a customer first!'); return; }
  const method = document.getElementById('paymentMethod').value;
  const rid    = cart[0].rid || 1;
  try {
    // Step 1: Create the order
    const orderRes = await fetch(BASE + '/orders', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ CustomerID: selectedCustomerID, RestaurantID: rid, PaymentMethod: method })
    });
    const orderData = await orderRes.json();
    if (orderData.error) { showMsg('errorMessage', '❌ ' + orderData.error, false); return; }
    const orderID = orderData.OrderID;

    // Step 2: Add each cart item
    for (const item of cart) {
      const ir = await fetch(BASE + '/orders/' + orderID + '/items', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ FoodItemID: item.id, Quantity: item.qty })
      });
      const id = await ir.json();
      if (id.error) console.warn('Item add error:', id.error);
    }
    showMsg('successMessage',
      `✅ Order #${orderID} placed! Payment via ${method}. Track it in the "Track Order" tab.`, true);
    clearCart();
  } catch(e) {
    showMsg('errorMessage', '❌ Checkout failed: ' + e.message, false);
  }
}

// ── Compare ────────────────────────────────────
async function loadFoodsForCompare() {
  const res   = await fetch(BASE + '/foods');
  const foods = await res.json();
  if (foods.error || !foods.length) return;
  document.getElementById('compareSelect').innerHTML =
    '<option value="">-- Select a food item --</option>' +
    foods.map(f => `<option value="${f.FoodItemID}">${f.Name} (${f.Restaurant})</option>`).join('');
}
async function comparePrice(foodId) {
  if (!foodId) return;
  try {
    const res  = await fetch(BASE + '/compare/' + foodId);
    const data = await res.json();
    if (data.error || !data.length) {
      document.getElementById('comparisonTable').innerHTML =
        `<tr><td colspan="3" style="color:#aaa">${data.error||'No competitor data'}</td></tr>`; return;
    }
    const cheapest = Math.min(...data.map(d => d.Price));
    document.getElementById('comparisonTable').innerHTML = data.map(item => {
      const best = parseFloat(item.Price) === cheapest;
      return `<tr class="${best?'best':''}">
        <td>${item.AppName}${best?' ⭐ Cheapest':''}</td>
        <td>₹${parseFloat(item.Price).toFixed(2)}</td>
        <td><button onclick="alert('Ordering from ${item.AppName}!')">Order</button></td>
      </tr>`;
    }).join('');
  } catch(e) {
    document.getElementById('comparisonTable').innerHTML =
      `<tr><td colspan="3" style="color:red">${e.message}</td></tr>`;
  }
}

// ── Track Order ────────────────────────────────
async function trackOrder() {
  const id = document.getElementById('trackOrderID').value;
  if (!id) { alert('Enter an Order ID'); return; }
  const res  = await fetch(BASE + '/orders/' + id + '/summary');
  const data = await res.json();
  if (data.error) {
    document.getElementById('trackResult').innerHTML = `<p style="color:red">❌ ${data.error}</p>`; return;
  }
  const steps = ['Pending','Confirmed','Preparing','Out for Delivery','Delivered'];
  const cur   = steps.indexOf(data.OrderStatus);
  document.getElementById('trackResult').innerHTML = `
    <div style="background:#fff;padding:20px;border-radius:10px;box-shadow:0 2px 5px rgba(0,0,0,.1)">
      <h3 style="margin-bottom:15px">Order #${data.OrderID} — ${data.Customer}</h3>
      <div class="tracking-bar">
        ${steps.map((s,i) => `
          <div class="step ${i<cur?'done':i===cur?'active':''}">
            <div class="step-circle">${i<cur?'✓':i===cur?'●':'○'}</div>
            <div class="step-label">${s}</div>
          </div>`).join('')}
      </div>
      <table style="margin-top:15px">
        <tr><th>Restaurant</th><td>${data.Restaurant}</td></tr>
        <tr><th>Total</th><td>₹${parseFloat(data.TotalAmount||0).toFixed(2)}</td></tr>
        <tr><th>Payment</th><td>${data.PaymentMethod||'—'} — <b>${data.PaymentStatus||'—'}</b></td></tr>
        <tr><th>Delivery Agent</th><td>${data.DeliveryAgent||'Not assigned yet'}</td></tr>
        <tr><th>Est. Delivery</th><td>${data.EstimatedMin} min</td></tr>
        <tr><th>Order Date</th><td>${data.OrderDate}</td></tr>
      </table>
    </div>`;
}

// ── Admin Foods ────────────────────────────────
async function adminLoadFoods() {
  const res   = await fetch(BASE + '/foods?all=1');
  const foods = await res.json();
  if (foods.error) { alert(foods.error); return; }
  document.getElementById('adminFoodTable').innerHTML = foods.length
    ? foods.map(f => `<tr>
        <td>${f.FoodItemID}</td><td>${f.Name}</td><td>${f.Restaurant}</td>
        <td>${f.Category}</td><td>₹${parseFloat(f.Price).toFixed(2)}</td><td>${f.Stock}</td>
        <td><span class="badge ${f.Available?'badge-green':'badge-red'}">${f.Available?'Yes':'No'}</span></td>
        <td><button class="btn-${f.Available?'red':'green'}" onclick="toggleAvailability(${f.FoodItemID},${f.Available})">
          ${f.Available?'⛔ Disable':'✅ Enable'}</button></td>
      </tr>`).join('')
    : '<tr><td colspan="8">No food items found</td></tr>';
}
async function adminAddFood() {
  const body = {
    RestaurantID: document.getElementById('adminRestaurantID').value,
    Name:         document.getElementById('adminFoodName').value.trim(),
    Category:     document.getElementById('adminFoodCategory').value.trim() || 'General',
    Price:        document.getElementById('adminFoodPrice').value,
    Stock:        document.getElementById('adminFoodStock').value || 50
  };
  if (!body.Name || !body.Price) { alert('Name and Price are required'); return; }
  const res  = await fetch(BASE + '/foods', { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body) });
  const data = await res.json();
  showAdminMsg('adminFoodMsg', data.error || `✅ Added! ID: ${data.FoodItemID}`, !data.error);
  if (!data.error) { adminLoadFoods(); loadFoodsForCompare(); }
}
async function toggleAvailability(id, current) {
  await fetch(BASE + '/foods/' + id, {
    method:'PATCH', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({ Availability: !current })
  });
  adminLoadFoods();
}

// ── Admin Orders ───────────────────────────────
const ORDER_STATUSES = ['Pending','Confirmed','Preparing','Out for Delivery','Delivered','Cancelled'];
async function adminLoadOrders() {
  const res    = await fetch(BASE + '/orders');
  const orders = await res.json();
  if (orders.error) { alert(orders.error); return; }
  document.getElementById('adminOrderTable').innerHTML = orders.length
    ? orders.map(o => `<tr>
        <td>${o.OrderID}</td><td>${o.Customer}</td><td>${o.Restaurant}</td>
        <td>₹${parseFloat(o.TotalAmount||0).toFixed(2)}</td>
        <td><span class="badge badge-orange">${o.Status}</span></td>
        <td>${o.PaymentMethod||'—'} / ${o.PaymentStatus||'—'}</td>
        <td>${o.OrderDate}</td>
        <td>
          <select id="st_${o.OrderID}">
            ${ORDER_STATUSES.map(s=>`<option ${s===o.Status?'selected':''}>${s}</option>`).join('')}
          </select>
          <button class="btn-blue" onclick="updateStatus(${o.OrderID})">Update</button>
        </td>
      </tr>`).join('')
    : '<tr><td colspan="8">No orders yet</td></tr>';
}
async function updateStatus(id) {
  const status = document.getElementById('st_'+id).value;
  const res    = await fetch(BASE+'/orders/'+id+'/status', {
    method:'PATCH', headers:{'Content-Type':'application/json'}, body:JSON.stringify({Status:status})
  });
  const data = await res.json();
  if (!data.error) adminLoadOrders();
  else alert(data.error);
}

// ── Admin Customers ────────────────────────────
async function adminLoadCustomers() {
  const res  = await fetch(BASE + '/customers');
  const data = await res.json();
  if (data.error) { alert(data.error); return; }
  document.getElementById('adminCustTable').innerHTML = data.length
    ? data.map(c=>`<tr>
        <td>${c.CustomerID}</td><td>${c.Name}</td><td>${c.Email}</td>
        <td>${c.Phone}</td><td>${c.Address}</td><td>${c.CreatedAt||''}</td>
      </tr>`).join('')
    : '<tr><td colspan="6">No customers</td></tr>';
}
async function adminAddCustomer() {
  const body = {
    Name:    document.getElementById('newCustName').value.trim(),
    Email:   document.getElementById('newCustEmail').value.trim(),
    Phone:   document.getElementById('newCustPhone').value.trim(),
    Address: document.getElementById('newCustAddress').value.trim()
  };
  if (!body.Name||!body.Email||!body.Phone||!body.Address) { alert('All fields required'); return; }
  const res  = await fetch(BASE+'/customers', { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body) });
  const data = await res.json();
  showAdminMsg('adminCustMsg', data.error||`✅ Customer added! ID: ${data.CustomerID}`, !data.error);
  if (!data.error) { adminLoadCustomers(); loadCustomersForSelect(); }
}

// ── Delivery ───────────────────────────────────
async function loadAgents() {
  const res    = await fetch(BASE + '/agents');
  const agents = await res.json();
  if (agents.error) return;
  document.getElementById('delAgentID').innerHTML =
    '<option value="">-- Select Agent --</option>' +
    agents.map(a=>`<option value="${a.AgentID}" ${!a.Available?'disabled':''}>${a.Name}${!a.Available?' (Busy)':''}</option>`).join('');
}
async function loadDeliveries() {
  const res  = await fetch(BASE + '/deliveries');
  const data = await res.json();
  if (data.error) { alert(data.error); return; }
  const DS = ['Not Assigned','Assigned','Picked Up','On the Way','Delivered'];
  document.getElementById('deliveryTable').innerHTML = data.length
    ? data.map(d=>`<tr>
        <td>${d.DeliveryID}</td><td>${d.OrderID}</td>
        <td>${d.AgentName||'—'}</td>
        <td><span class="badge badge-orange">${d.Status}</span></td>
        <td>${d.EstimatedMin} min</td>
        <td>${d.AssignedAt||'—'}</td><td>${d.DeliveredAt||'—'}</td>
        <td>
          <select id="ds_${d.DeliveryID}">
            ${DS.map(s=>`<option ${s===d.Status?'selected':''}>${s}</option>`).join('')}
          </select>
          <button class="btn-blue" onclick="updateDeliveryStatus(${d.DeliveryID})">Update</button>
        </td>
      </tr>`).join('')
    : '<tr><td colspan="8">No deliveries yet</td></tr>';
}
async function assignAgent() {
  const oid = document.getElementById('delOrderID').value;
  const aid = document.getElementById('delAgentID').value;
  if (!oid||!aid) { alert('Enter Order ID and select an Agent'); return; }
  const res  = await fetch(BASE+'/deliveries/assign', {
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({ OrderID: parseInt(oid), AgentID: parseInt(aid) })
  });
  const data = await res.json();
  showAdminMsg('delMsg', data.error||'✅ Agent assigned!', !data.error);
  loadDeliveries(); loadAgents();
}
async function updateDeliveryStatus(delID) {
  const status = document.getElementById('ds_'+delID).value;
  await fetch(BASE+'/deliveries/'+delID, {
    method:'PATCH', headers:{'Content-Type':'application/json'}, body:JSON.stringify({Status:status})
  });
  loadDeliveries();
}

// ── Utils ──────────────────────────────────────
function showMsg(id, msg, success) {
  const el = document.getElementById(id);
  if (!el) return;
  el.className = 'msg ' + (success ? 'msg-success' : 'msg-error');
  el.innerHTML = msg; el.style.display = 'block';
  setTimeout(() => el.style.display = 'none', 4000);
}
function showAdminMsg(id, msg, success) {
  const el = document.getElementById(id);
  if (!el) return;
  el.className = 'msg ' + (success ? 'msg-success' : 'msg-error');
  el.innerText = msg; el.style.display = 'block';
  setTimeout(() => el.style.display = 'none', 3500);
}

window.addEventListener('DOMContentLoaded', () => {
  loadFoods();
  loadCustomersForSelect();
});
</script>
</body>
</html>"""


# ====================================================
# FLASK ROUTES
# ====================================================

@app.route('/')
def index():
    return HTML, 200, {'Content-Type': 'text/html; charset=utf-8'}


# ─── FOODS ───────────────────────────────────────────────────
@app.route('/foods', methods=['GET'])
def get_foods():
    show_all = request.args.get('all') == '1'
    try:
        cur = get_cursor()
        sql = """
            SELECT f.FoodItemID, f.Name, f.Category, f.Price,
                   f.Stock, f.Availability, f.RestaurantID,
                   r.Name AS Restaurant
            FROM FoodItem f
            JOIN Restaurant r ON f.RestaurantID = r.RestaurantID
        """
        if not show_all:
            sql += " WHERE f.Availability = 1"
        sql += " ORDER BY f.RestaurantID, f.Name"
        cur.execute(sql)
        rows = cur.fetchall()
        cur.close()
        # DictCursor → rows are already dicts
        result = []
        for row in rows:
            result.append({
                "FoodItemID":   row['FoodItemID'],
                "Name":         row['Name'],
                "Category":     row['Category'],
                "Price":        float(row['Price']),
                "Stock":        row['Stock'],
                "Available":    bool(row['Availability']),
                "RestaurantID": row['RestaurantID'],
                "Restaurant":   row['Restaurant']
            })
        return jsonify(result)
    except Exception as e:
        print("ERROR /foods GET:", e)
        return jsonify({"error": str(e)}), 500


@app.route('/foods', methods=['POST'])
def add_food():
    try:
        data = request.get_json()
        cur  = get_cursor()
        cur.execute("""
            INSERT INTO FoodItem (RestaurantID, Name, Category, Price, Stock)
            VALUES (%s, %s, %s, %s, %s)
        """, (data['RestaurantID'], data['Name'],
              data.get('Category', 'General'),
              data['Price'], data.get('Stock', 50)))
        mysql.connection.commit()
        fid = cur.lastrowid
        cur.close()
        return jsonify({"message": "Food added!", "FoodItemID": fid}), 201
    except Exception as e:
        print("ERROR /foods POST:", e)
        return jsonify({"error": str(e)}), 500


@app.route('/foods/<int:food_id>', methods=['PATCH'])
def toggle_food(food_id):
    try:
        data = request.get_json()
        cur  = get_cursor()
        cur.execute("UPDATE FoodItem SET Availability=%s WHERE FoodItemID=%s",
                    (1 if data['Availability'] else 0, food_id))
        mysql.connection.commit()
        cur.close()
        return jsonify({"message": "Updated!"})
    except Exception as e:
        print("ERROR /foods PATCH:", e)
        return jsonify({"error": str(e)}), 500


# ─── PRICE COMPARE ───────────────────────────────────────────
@app.route('/compare/<int:food_id>', methods=['GET'])
def compare(food_id):
    try:
        cur = get_cursor()
        cur.execute("SELECT Price FROM FoodItem WHERE FoodItemID=%s", (food_id,))
        own = cur.fetchone()
        cur.execute("""
            SELECT ca.AppName, cm.CompetitorPrice
            FROM CompetitorMenuItem cm
            JOIN CompetitorApp ca ON cm.AppID = ca.AppID
            WHERE cm.FoodItemID = %s
            ORDER BY cm.CompetitorPrice ASC
        """, (food_id,))
        rows = cur.fetchall()
        cur.close()
        result = []
        if own:
            result.append({"AppName": "Our App ⭐", "Price": float(own['Price'])})
        for r in rows:
            result.append({"AppName": r['AppName'], "Price": float(r['CompetitorPrice'])})
        result.sort(key=lambda x: x["Price"])
        return jsonify(result)
    except Exception as e:
        print("ERROR /compare:", e)
        return jsonify({"error": str(e)}), 500


# ─── ORDERS ──────────────────────────────────────────────────
@app.route('/orders', methods=['POST'])
def place_order():
    """
    Uses stored procedure PlaceOrder via direct SQL call
    (avoids callproc OUT-param issues with flask-mysqldb).
    """
    try:
        data   = request.get_json()
        cid    = int(data.get('CustomerID', 1))
        rid    = int(data.get('RestaurantID', 1))
        method = data.get('PaymentMethod', 'Cash')
        cur    = get_cursor()

        # Call stored procedure — use SET @out then SELECT @out pattern
        cur.execute("SET @oid = 0")
        cur.execute("CALL PlaceOrder(%s, %s, %s, @oid)", (cid, rid, method))
        mysql.connection.commit()
        cur.execute("SELECT @oid AS OrderID")
        row = cur.fetchone()
        cur.close()
        oid = row['OrderID'] if row else None
        if not oid:
            return jsonify({"error": "Order creation failed — check stored procedure"}), 500
        return jsonify({"message": "Order created!", "OrderID": int(oid)}), 201
    except Exception as e:
        print("ERROR /orders POST:", e)
        return jsonify({"error": str(e)}), 500


@app.route('/orders/<int:order_id>/items', methods=['POST'])
def add_order_item(order_id):
    """Uses stored procedure AddOrderItem."""
    try:
        data = request.get_json()
        fid  = int(data['FoodItemID'])
        qty  = int(data.get('Quantity', 1))
        cur  = get_cursor()
        cur.execute("CALL AddOrderItem(%s, %s, %s)", (order_id, fid, qty))
        mysql.connection.commit()
        cur.close()
        return jsonify({"message": "Item added!"}), 201
    except Exception as e:
        print("ERROR /orders/items POST:", e)
        return jsonify({"error": str(e)}), 500


@app.route('/orders', methods=['GET'])
def get_orders():
    try:
        cur = get_cursor()
        cur.execute("""
            SELECT o.OrderID, c.Name AS Customer, r.Name AS Restaurant,
                   o.TotalAmount, o.Status, o.OrderDate,
                   p.Method AS PaymentMethod, p.Status AS PaymentStatus
            FROM Orders o
            JOIN Customer   c ON o.CustomerID   = c.CustomerID
            JOIN Restaurant r ON o.RestaurantID = r.RestaurantID
            LEFT JOIN Payment p ON o.OrderID    = p.OrderID
            ORDER BY o.OrderDate DESC
        """)
        rows = cur.fetchall()
        cur.close()
        return jsonify([{
            "OrderID":       row['OrderID'],
            "Customer":      row['Customer'],
            "Restaurant":    row['Restaurant'],
            "TotalAmount":   float(row['TotalAmount'] or 0),
            "Status":        row['Status'],
            "OrderDate":     str(row['OrderDate']),
            "PaymentMethod": row['PaymentMethod'],
            "PaymentStatus": row['PaymentStatus']
        } for row in rows])
    except Exception as e:
        print("ERROR /orders GET:", e)
        return jsonify({"error": str(e)}), 500


@app.route('/orders/<int:order_id>/status', methods=['PATCH'])
def update_order_status(order_id):
    """Uses stored procedure UpdateOrderStatus; triggers cascade automatically."""
    try:
        data   = request.get_json()
        status = data.get('Status', 'Pending')
        cur    = get_cursor()
        cur.execute("CALL UpdateOrderStatus(%s, %s)", (order_id, status))
        mysql.connection.commit()
        cur.close()
        return jsonify({"message": "Status updated!"})
    except Exception as e:
        print("ERROR /orders status PATCH:", e)
        return jsonify({"error": str(e)}), 500


@app.route('/orders/<int:order_id>/summary', methods=['GET'])
def order_summary(order_id):
    """Uses stored procedure GetOrderSummary — fetches via SELECT after CALL."""
    try:
        cur = get_cursor()
        cur.execute("CALL GetOrderSummary(%s)", (order_id,))
        row = cur.fetchone()
        cur.close()
        if not row:
            return jsonify({"error": "Order not found"}), 404
        return jsonify({
            "OrderID":       row['OrderID'],
            "Customer":      row['Customer'],
            "CustomerPhone": row['CustomerPhone'],
            "Restaurant":    row['Restaurant'],
            "TotalAmount":   float(row['TotalAmount'] or 0),
            "OrderStatus":   row['OrderStatus'],
            "OrderDate":     str(row['OrderDate']),
            "PaymentMethod": row['PaymentMethod'],
            "PaymentStatus": row['PaymentStatus'],
            "DeliveryStatus":row['DeliveryStatus'],
            "DeliveryAgent": row['DeliveryAgent'],
            "EstimatedMin":  row['EstimatedMin']
        })
    except Exception as e:
        print("ERROR /orders/summary:", e)
        return jsonify({"error": str(e)}), 500


# ─── CUSTOMERS ───────────────────────────────────────────────
@app.route('/customers', methods=['GET'])
def get_customers():
    try:
        cur = get_cursor()
        cur.execute("SELECT CustomerID, Name, Email, Phone, Address, CreatedAt FROM Customer ORDER BY CustomerID")
        rows = cur.fetchall()
        cur.close()
        return jsonify([{
            "CustomerID": row['CustomerID'],
            "Name":       row['Name'],
            "Email":      row['Email'],
            "Phone":      row['Phone'],
            "Address":    row['Address'],
            "CreatedAt":  str(row['CreatedAt'])
        } for row in rows])
    except Exception as e:
        print("ERROR /customers GET:", e)
        return jsonify({"error": str(e)}), 500


@app.route('/customers', methods=['POST'])
def add_customer():
    try:
        data = request.get_json()
        cur  = get_cursor()
        cur.execute("""
            INSERT INTO Customer (Name, Email, Phone, Address)
            VALUES (%s, %s, %s, %s)
        """, (data['Name'], data['Email'], data['Phone'], data['Address']))
        mysql.connection.commit()
        cid = cur.lastrowid
        cur.close()
        return jsonify({"message": "Customer added!", "CustomerID": cid}), 201
    except Exception as e:
        print("ERROR /customers POST:", e)
        return jsonify({"error": str(e)}), 500


# ─── DELIVERIES ──────────────────────────────────────────────
@app.route('/deliveries', methods=['GET'])
def get_deliveries():
    try:
        cur = get_cursor()
        cur.execute("""
            SELECT d.DeliveryID, d.OrderID, da.Name AS AgentName,
                   d.Status, d.EstimatedMin, d.AssignedAt, d.DeliveredAt
            FROM Delivery d
            LEFT JOIN DeliveryAgent da ON d.AgentID = da.AgentID
            ORDER BY d.DeliveryID DESC
        """)
        rows = cur.fetchall()
        cur.close()
        return jsonify([{
            "DeliveryID":  row['DeliveryID'],
            "OrderID":     row['OrderID'],
            "AgentName":   row['AgentName'],
            "Status":      row['Status'],
            "EstimatedMin":row['EstimatedMin'],
            "AssignedAt":  str(row['AssignedAt']) if row['AssignedAt'] else None,
            "DeliveredAt": str(row['DeliveredAt']) if row['DeliveredAt'] else None
        } for row in rows])
    except Exception as e:
        print("ERROR /deliveries GET:", e)
        return jsonify({"error": str(e)}), 500


@app.route('/deliveries/assign', methods=['POST'])
def assign_delivery():
    """Uses stored procedure AssignDeliveryAgent."""
    try:
        data     = request.get_json()
        order_id = int(data['OrderID'])
        agent_id = int(data['AgentID'])
        cur      = get_cursor()
        cur.execute("CALL AssignDeliveryAgent(%s, %s)", (order_id, agent_id))
        mysql.connection.commit()
        cur.close()
        return jsonify({"message": "Agent assigned!"})
    except Exception as e:
        print("ERROR /deliveries/assign:", e)
        return jsonify({"error": str(e)}), 500


@app.route('/deliveries/<int:delivery_id>', methods=['PATCH'])
def update_delivery(delivery_id):
    try:
        data   = request.get_json()
        status = data.get('Status')
        cur    = get_cursor()
        cur.execute("UPDATE Delivery SET Status=%s WHERE DeliveryID=%s", (status, delivery_id))
        mysql.connection.commit()
        cur.close()
        return jsonify({"message": "Delivery status updated!"})
    except Exception as e:
        print("ERROR /deliveries PATCH:", e)
        return jsonify({"error": str(e)}), 500


# ─── AGENTS ──────────────────────────────────────────────────
@app.route('/agents', methods=['GET'])
def get_agents():
    try:
        cur = get_cursor()
        cur.execute("SELECT AgentID, Name, Phone, Available FROM DeliveryAgent ORDER BY AgentID")
        rows = cur.fetchall()
        cur.close()
        return jsonify([{
            "AgentID":   row['AgentID'],
            "Name":      row['Name'],
            "Phone":     row['Phone'],
            "Available": bool(row['Available'])
        } for row in rows])
    except Exception as e:
        print("ERROR /agents GET:", e)
        return jsonify({"error": str(e)}), 500


# ====================================================
if __name__ == '__main__':
    print("\n✅ Open browser → http://127.0.0.1:5000/")
    app.run(debug=True, host='0.0.0.0', port=5000)