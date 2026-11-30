import json

with open('PUBLIC/products.json', 'r', encoding='utf-8') as f:
    products = json.load(f)

html_content = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>DMSD Fashion | Luxury & Heritage Indian Couture</title>
  <link rel="icon" type="image/jpeg" href="images/logo.jpeg">
  <!-- Bootstrap 5 CSS & FontAwesome -->
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
  <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,500;0,700;1,400&family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap" rel="stylesheet">
  
  <style>
    :root {{
      --primary-navy: #0d1b2a;
      --secondary-navy: #1b263b;
      --accent-gold: #c5a059;
      --accent-gold-hover: #b08d46;
      --light-bg: #f8f9fa;
      --card-bg: #ffffff;
      --text-dark: #1e293b;
      --text-muted: #64748b;
    }}
    body {{
      font-family: 'Plus Jakarta Sans', sans-serif;
      background-color: var(--light-bg);
      color: var(--text-dark);
      overflow-x: hidden;
    }}
    .font-serif {{
      font-family: 'Playfair Display', serif;
    }}
    .bg-navy {{
      background-color: var(--primary-navy) !important;
    }}
    .text-gold {{
      color: var(--accent-gold) !important;
    }}
    .btn-gold {{
      background: linear-gradient(135deg, #d4af37, #c5a059);
      color: #0d1b2a;
      font-weight: 600;
      border: none;
      transition: all 0.3s ease;
    }}
    .btn-gold:hover {{
      background: linear-gradient(135deg, #c5a059, #b08d46);
      color: #ffffff;
      transform: translateY(-2px);
      box-shadow: 0 4px 12px rgba(197, 160, 89, 0.4);
    }}
    .navbar {{
      box-shadow: 0 4px 20px rgba(0,0,0,0.15);
      border-bottom: 2px solid var(--accent-gold);
    }}
    .brand-logo {{
      width: 48px;
      height: 48px;
      border-radius: 50%;
      object-fit: cover;
      border: 2px solid var(--accent-gold);
    }}
    .hero-banner {{
      background: linear-gradient(rgba(13, 27, 42, 0.85), rgba(27, 38, 59, 0.9)), url('images/logo.jpeg') center/cover no-repeat;
      color: white;
      padding: 70px 20px 50px;
      text-align: center;
      position: relative;
    }}
    .category-pill {{
      padding: 10px 22px;
      border-radius: 30px;
      font-size: 0.95rem;
      font-weight: 600;
      cursor: pointer;
      border: 1px solid #e2e8f0;
      background: white;
      color: #475569;
      transition: all 0.25s ease;
    }}
    .category-pill.active, .category-pill:hover {{
      background-color: var(--primary-navy);
      color: var(--accent-gold);
      border-color: var(--primary-navy);
      box-shadow: 0 4px 10px rgba(13, 27, 42, 0.15);
    }}
    .product-card {{
      background: white;
      border-radius: 12px;
      overflow: hidden;
      border: 1px solid #edf2f7;
      transition: transform 0.3s ease, box-shadow 0.3s ease;
      height: 100%;
      display: flex;
      flex-direction: column;
    }}
    .product-card:hover {{
      transform: translateY(-6px);
      box-shadow: 0 12px 24px rgba(0,0,0,0.08);
    }}
    .card-img-wrapper {{
      position: relative;
      padding-top: 110%;
      overflow: hidden;
      background: #f1f5f9;
    }}
    .card-img-wrapper img {{
      position: absolute;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
      object-fit: cover;
      transition: transform 0.5s ease;
    }}
    .product-card:hover .card-img-wrapper img {{
      transform: scale(1.06);
    }}
    .badge-stock {{
      position: absolute;
      top: 12px;
      right: 12px;
      font-size: 0.75rem;
      padding: 5px 10px;
      border-radius: 20px;
      font-weight: 600;
    }}
    .badge-dept {{
      position: absolute;
      top: 12px;
      left: 12px;
      font-size: 0.75rem;
      padding: 5px 10px;
      border-radius: 20px;
      background: rgba(13, 27, 42, 0.85);
      color: var(--accent-gold);
      backdrop-filter: blur(4px);
    }}
    /* Cart Drawer */
    #cartDrawer {{
      position: fixed;
      top: 0;
      right: -420px;
      width: 400px;
      max-width: 90vw;
      height: 100vh;
      background: white;
      box-shadow: -5px 0 25px rgba(0,0,0,0.25);
      z-index: 1050;
      transition: right 0.35s ease;
      display: flex;
      flex-direction: column;
    }}
    #cartDrawer.open {{
      right: 0;
    }}
    .cart-overlay {{
      display: none;
      position: fixed;
      top: 0;
      left: 0;
      width: 100vw;
      height: 100vh;
      background: rgba(0,0,0,0.5);
      z-index: 1040;
    }}
    .cart-overlay.open {{
      display: block;
    }}
    .tracking-step.completed {{
      color: #10b981;
    }}
  </style>
</head>
<body>

  <!-- Cart Backdrop -->
  <div class="cart-overlay" id="cartOverlay" onclick="toggleCart()"></div>

  <!-- Top Announcement Bar -->
  <div class="bg-navy text-center py-2 text-white small d-flex justify-content-center align-items-center gap-3">
    <span><i class="fas fa-gem text-gold me-1"></i> Festive Couture Sale: Up to 40% Off</span>
    <span class="d-none d-md-inline">|</span>
    <span class="d-none d-md-inline"><i class="fas fa-truck text-gold me-1"></i> Express Air Courier Across India</span>
    <span>|</span>
    <span class="text-gold"><i class="fas fa-phone-alt me-1"></i> +91 63748 70794</span>
  </div>

  <!-- Main Navigation -->
  <nav class="navbar navbar-expand-lg bg-navy navbar-dark sticky-top py-3">
    <div class="container">
      <a class="navbar-brand d-flex align-items-center gap-2" href="#">
        <img src="images/logo.jpeg" alt="DMSD Logo" class="brand-logo">
        <div>
          <span class="font-serif fw-bold fs-4 text-white tracking-wide">DMSD</span>
          <span class="text-gold fw-bold fs-4">FASHION</span>
          <small class="d-block text-white-50" style="font-size: 0.65rem; letter-spacing: 2px;">HAUTE COUTURE</small>
        </div>
      </a>

      <!-- Search Input -->
      <div class="mx-auto w-50 d-none d-lg-block">
        <div class="input-group">
          <input type="text" id="searchInput" class="form-control rounded-start-pill ps-3" placeholder="Search 400+ Sarees, Kurtas, Gowns, Footwear..." onkeyup="filterProducts()">
          <button class="btn btn-gold rounded-end-pill px-4" type="button" onclick="filterProducts()">
            <i class="fas fa-search"></i>
          </button>
        </div>
      </div>

      <div class="d-flex align-items-center gap-3">
        <!-- Watch Intro Video Modal Trigger -->
        <button class="btn btn-outline-warning btn-sm text-gold rounded-pill px-3" data-bs-toggle="modal" data-bs-target="#introModal">
          <i class="fas fa-play-circle me-1"></i> Intro Video
        </button>

        <!-- Cart Icon -->
        <button class="btn btn-outline-light position-relative rounded-pill px-3" onclick="toggleCart()">
          <i class="fas fa-shopping-bag text-gold me-1"></i>
          <span class="d-none d-sm-inline">Cart</span>
          <span class="position-absolute top-0 start-100 translate-middle badge rounded-pill bg-danger" id="cartBadge">0</span>
        </button>
      </div>
    </div>
  </nav>

  <!-- Mobile Search Bar -->
  <div class="container d-lg-none mt-3">
    <div class="input-group">
      <input type="text" id="mobileSearchInput" class="form-control rounded-start-pill" placeholder="Search dresses, kurtas, bags..." onkeyup="syncAndFilter(this.value)">
      <button class="btn btn-gold rounded-end-pill px-3" onclick="filterProducts()"><i class="fas fa-search"></i></button>
    </div>
  </div>

  <!-- Hero Banner -->
  <section class="hero-banner">
    <div class="container">
      <span class="badge bg-warning text-dark px-3 py-2 rounded-pill fw-bold text-uppercase mb-3">Live On Firebase Hosting</span>
      <h1 class="display-4 font-serif fw-bold text-gold mb-3">Royal Elegance & Contemporary Fashion</h1>
      <p class="lead text-white-50 max-w-600 mx-auto mb-4" style="max-width: 700px;">
        Discover handcrafted Sarees, Designer Kurtas, Luxury Western Wear, and Curated Indian Accessories with real-time dynamic UPI payment and Delhivery Express live tracking.
      </p>
      <div class="d-flex justify-content-center gap-3 flex-wrap">
        <a href="#catalog" class="btn btn-gold btn-lg rounded-pill px-4">Explore 400+ Dresses</a>
        <button class="btn btn-outline-light btn-lg rounded-pill px-4" data-bs-toggle="modal" data-bs-target="#introModal">
          <i class="fas fa-play me-2"></i> Watch 4K Intro
        </button>
      </div>
    </div>
  </section>

  <!-- Department Filter Pills -->
  <div class="container my-4" id="catalog">
    <div class="d-flex justify-content-center flex-wrap gap-2 py-2">
      <button class="category-pill active" onclick="setDepartment('All', this)">
        <i class="fas fa-th-large me-1"></i> All Collections (<span id="countAll">407</span>)
      </button>
      <button class="category-pill" onclick="setDepartment(\\"Women's Fashion\\", this)">
        <i class="fas fa-female me-1"></i> Women's Fashion (<span id="countWomen">102</span>)
      </button>
      <button class="category-pill" onclick="setDepartment(\\"Men's Fashion\\", this)">
        <i class="fas fa-male me-1"></i> Men's Fashion (<span id="countMen">100</span>)
      </button>
      <button class="category-pill" onclick="setDepartment(\\"Kids' Fashion\\", this)">
        <i class="fas fa-child me-1"></i> Kids' Fashion (<span id="countKids">101</span>)
      </button>
      <button class="category-pill" onclick="setDepartment(\\"Footwear & Accessories\\", this)">
        <i class="fas fa-shoe-prints me-1"></i> Footwear & Accessories (<span id="countFootwear">104</span>)
      </button>
    </div>

    <!-- Active Filter Status & Sorting -->
    <div class="d-flex justify-content-between align-items-center mt-3 pt-3 border-top">
      <div class="small text-muted">
        Showing <strong id="visibleCount" class="text-dark">407</strong> luxury outfits
      </div>
      <div class="d-flex align-items-center gap-2">
        <label for="sortBy" class="small text-muted d-none d-sm-block">Sort:</label>
        <select id="sortBy" class="form-select form-select-sm rounded-pill" style="width: 180px;" onchange="filterProducts()">
          <option value="featured">Featured Collection</option>
          <option value="price-asc">Price: Low to High</option>
          <option value="price-desc">Price: High to Low</option>
          <option value="stock">In Stock Only</option>
        </select>
      </div>
    </div>
  </div>

  <!-- Products Grid -->
  <div class="container mb-5">
    <div class="row row-cols-2 row-cols-md-3 row-cols-lg-4 g-3 g-md-4" id="productsGrid">
      <!-- Injected via JavaScript -->
    </div>
    <div id="noProductsMsg" class="text-center py-5 d-none">
      <i class="fas fa-search-minus fa-3x text-muted mb-3"></i>
      <h4 class="fw-bold">No dresses found</h4>
      <p class="text-muted">Try adjusting your search terms or category selection.</p>
    </div>
  </div>

  <!-- Intro Video Modal -->
  <div class="modal fade" id="introModal" tabindex="-1" aria-hidden="true">
    <div class="modal-dialog modal-lg modal-dialog-centered">
      <div class="modal-content bg-navy border-0 rounded-4 overflow-hidden">
        <div class="modal-header border-0 pb-0">
          <h5 class="modal-title font-serif text-gold">DMSD Fashion | Official Brand Story</h5>
          <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal" aria-label="Close"></button>
        </div>
        <div class="modal-body p-4 text-center">
          <video controls autoplay muted playsinline class="w-100 rounded-3 shadow" style="max-height: 480px; object-fit: contain;">
            <source src="videos/intro.mp4" type="video/mp4">
            Your browser does not support the video tag.
          </video>
        </div>
      </div>
    </div>
  </div>

  <!-- Quick View Modal -->
  <div class="modal fade" id="quickViewModal" tabindex="-1" aria-hidden="true">
    <div class="modal-dialog modal-lg modal-dialog-centered">
      <div class="modal-content border-0 rounded-4 overflow-hidden" id="quickViewContent">
        <!-- Injected via JS -->
      </div>
    </div>
  </div>

  <!-- Razorpay Dynamic UPI Modal -->
  <div class="modal fade" id="razorpayModal" tabindex="-1" aria-hidden="true">
    <div class="modal-dialog modal-dialog-centered">
      <div class="modal-content border-0 rounded-4 shadow-lg overflow-hidden">
        <div class="bg-navy p-3 text-white text-center position-relative">
          <img src="images/logo.jpeg" alt="Logo" class="rounded-circle border border-warning" style="width: 44px; height: 44px;">
          <h5 class="mt-2 mb-0 font-serif text-gold">Razorpay Real-Time UPI Gateway</h5>
          <small class="text-white-50">Verified Merchant: DMSD Fashion (darunraj365@oksbi)</small>
          <button type="button" class="btn-close btn-close-white position-absolute top-0 end-0 m-3" data-bs-dismiss="modal"></button>
        </div>
        <div class="modal-body p-4 text-center">
          <div class="alert alert-warning py-2 small d-flex justify-content-between align-items-center mb-3">
            <span><i class="fas fa-clock text-danger me-1"></i> Session Expires in:</span>
            <strong class="text-danger" id="upiTimer">05:00</strong>
          </div>
          
          <h3 class="fw-bold text-dark mb-1" id="upiModalAmount">₹0.00</h3>
          <p class="text-muted small">Scan with GPay, PhonePe, Paytm, BHIM or any UPI App</p>

          <div class="my-3 p-3 bg-light rounded-3 d-inline-block border">
            <img id="upiQrImage" src="" alt="UPI QR Code" style="width: 200px; height: 200px;" class="img-fluid rounded">
            <div class="small text-muted mt-2">VPA: <strong>darunraj365@oksbi</strong></div>
          </div>

          <div class="d-flex justify-content-center gap-3 my-2">
            <span class="badge bg-light text-dark border"><i class="fab fa-google-pay text-primary"></i> GPay</span>
            <span class="badge bg-light text-dark border"><i class="fas fa-wallet text-purple"></i> PhonePe</span>
            <span class="badge bg-light text-dark border"><i class="fas fa-money-check-alt text-info"></i> Paytm</span>
            <span class="badge bg-light text-dark border"><i class="fas fa-university text-success"></i> SBI UPI</span>
          </div>

          <hr class="my-3">

          <button class="btn btn-success w-100 py-3 rounded-pill fw-bold shadow-sm" onclick="completePaymentSimulation()">
            <i class="fas fa-check-circle me-2"></i> Simulate Mobile UPI Payment Success
          </button>
        </div>
      </div>
    </div>
  </div>

  <!-- Order Success & Courier Tracking Modal -->
  <div class="modal fade" id="orderSuccessModal" tabindex="-1" aria-hidden="true">
    <div class="modal-dialog modal-lg modal-dialog-centered">
      <div class="modal-content border-0 rounded-4 overflow-hidden">
        <div class="bg-success text-white p-4 text-center">
          <i class="fas fa-check-circle fa-4x mb-2 animate__animated animate__bounceIn"></i>
          <h3 class="font-serif fw-bold mb-1">Payment Successful & Order Confirmed!</h3>
          <p class="mb-0 text-white-50">Thank you for shopping with DMSD Fashion.</p>
        </div>
        <div class="modal-body p-4">
          <!-- SMS & WhatsApp Previews -->
          <div class="row g-3 mb-4">
            <div class="col-md-6">
              <div class="p-3 bg-light rounded-3 border">
                <div class="small fw-bold text-primary mb-1"><i class="fas fa-comment-dots me-1"></i> SMS Alert (VK-DMSDFS)</div>
                <div class="small text-muted font-monospace" id="smsPreviewText">
                  Dear Customer, your DMSD order #DMSD-89421 for ₹0 is confirmed. Delhivery Express Air Cargo AWB: DEL-DMSD-84920412.
                </div>
              </div>
            </div>
            <div class="col-md-6">
              <div class="p-3 bg-light rounded-3 border">
                <div class="small fw-bold text-success mb-1"><i class="fab fa-whatsapp me-1"></i> WhatsApp Notification</div>
                <div class="small text-muted">
                  Hi Darunraj! Your couture parcel has been packed at our Tirupur Master Fulfillment Hub. Tracking link active below.
                </div>
              </div>
            </div>
          </div>

          <!-- Delhivery Live Tracking Timeline -->
          <div class="card border-0 shadow-sm rounded-3">
            <div class="card-header bg-navy text-white d-flex justify-content-between align-items-center py-3">
              <div>
                <span class="badge bg-warning text-dark me-2">Delhivery Air Cargo</span>
                <strong>AWB: DEL-DMSD-84920412</strong>
              </div>
              <span class="badge bg-success">Status: In Transit</span>
            </div>
            <div class="card-body p-4">
              <div class="d-flex flex-column gap-3">
                <div class="d-flex gap-3 align-items-center text-success">
                  <i class="fas fa-check-circle fa-lg"></i>
                  <div>
                    <strong class="d-block">Order Placed & Payment Verified</strong>
                    <small class="text-muted">Razorpay ID: pay_simulated_realtime_success</small>
                  </div>
                </div>
                <div class="d-flex gap-3 align-items-center text-success">
                  <i class="fas fa-check-circle fa-lg"></i>
                  <div>
                    <strong class="d-block">Packed & Sealed at DMSD Tirupur Hub</strong>
                    <small class="text-muted">Quality checked with tamper-evident seal</small>
                  </div>
                </div>
                <div class="d-flex gap-3 align-items-center text-primary">
                  <i class="fas fa-plane-departure fa-lg"></i>
                  <div>
                    <strong class="d-block">Delhivery Air Cargo Transit</strong>
                    <small class="text-muted">Dispatched to Coimbatore Airport Hub</small>
                  </div>
                </div>
                <div class="d-flex gap-3 align-items-center text-muted">
                  <i class="fas fa-shipping-fast fa-lg"></i>
                  <div>
                    <strong class="d-block">Out for Delivery</strong>
                    <small class="text-muted">Expected delivery within 48 Hours</small>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div class="text-center mt-4">
            <button class="btn btn-navy bg-navy text-gold rounded-pill px-4" data-bs-dismiss="modal">
              Continue Shopping
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>

  <!-- Cart Slide-out Drawer -->
  <div id="cartDrawer">
    <div class="p-3 bg-navy text-white d-flex justify-content-between align-items-center">
      <h5 class="mb-0 font-serif text-gold"><i class="fas fa-shopping-bag me-2"></i> Your Shopping Bag</h5>
      <button class="btn-close btn-close-white" onclick="toggleCart()"></button>
    </div>
    <div class="p-3 overflow-auto flex-grow-1" id="cartItemsList">
      <!-- Injected via JS -->
    </div>
    <div class="p-3 bg-light border-top">
      <div class="d-flex justify-content-between mb-2">
        <span class="text-muted">Subtotal:</span>
        <strong id="cartSubtotal">₹0</strong>
      </div>
      <div class="d-flex justify-content-between mb-2">
        <span class="text-muted">Express Shipping:</span>
        <span class="text-success fw-bold">FREE</span>
      </div>
      <hr>
      <div class="d-flex justify-content-between mb-3 fs-5">
        <strong>Total Amount:</strong>
        <strong class="text-navy" id="cartTotal">₹0</strong>
      </div>
      <button class="btn btn-gold w-100 py-3 rounded-pill fw-bold" onclick="openRazorpayCheckout()">
        <i class="fas fa-lock me-2"></i> Pay with Dynamic UPI QR
      </button>
    </div>
  </div>

  <!-- Footer -->
  <footer class="bg-navy text-white pt-5 pb-4 mt-5">
    <div class="container">
      <div class="row g-4">
        <div class="col-lg-4">
          <div class="d-flex align-items-center gap-2 mb-3">
            <img src="images/logo.jpeg" alt="DMSD Logo" class="brand-logo">
            <h4 class="font-serif text-gold mb-0">DMSD FASHION</h4>
          </div>
          <p class="text-white-50 small">
            Curating India's most exquisite ethnic sarees, designer sherwanis, festive kidswear, and handcrafted leather accessories.
          </p>
          <div class="text-white-50 small">
            <p class="mb-1"><i class="fas fa-map-marker-alt text-gold me-2"></i> DMSD Luxury Couture, Tamil Nadu, India</p>
            <p class="mb-1"><i class="fas fa-phone-alt text-gold me-2"></i> +91 63748 70794</p>
            <p class="mb-0"><i class="fas fa-envelope text-gold me-2"></i> darunraj365@gmail.com</p>
          </div>
        </div>

        <div class="col-6 col-lg-2">
          <h6 class="text-gold font-serif mb-3">Categories</h6>
          <ul class="list-unstyled small text-white-50">
            <li class="mb-2"><a href="#catalog" onclick="setDepartment(\\"Women's Fashion\\")" class="text-white-50 text-decoration-none">Women's Sarees</a></li>
            <li class="mb-2"><a href="#catalog" onclick="setDepartment(\\"Men's Fashion\\")" class="text-white-50 text-decoration-none">Men's Sherwanis</a></li>
            <li class="mb-2"><a href="#catalog" onclick="setDepartment(\\"Kids' Fashion\\")" class="text-white-50 text-decoration-none">Kids' Ethnic Sets</a></li>
            <li class="mb-2"><a href="#catalog" onclick="setDepartment(\\"Footwear & Accessories\\")" class="text-white-50 text-decoration-none">Footwear & Juttis</a></li>
          </ul>
        </div>

        <div class="col-6 col-lg-2">
          <h6 class="text-gold font-serif mb-3">Secure Gateways</h6>
          <ul class="list-unstyled small text-white-50">
            <li class="mb-2"><i class="fas fa-shield-alt text-success me-1"></i> Razorpay UPI</li>
            <li class="mb-2"><i class="fab fa-google-pay text-primary me-1"></i> Google Pay</li>
            <li class="mb-2"><i class="fas fa-plane text-warning me-1"></i> Delhivery Air</li>
            <li class="mb-2"><i class="fas fa-undo text-info me-1"></i> 7-Day Returns</li>
          </ul>
        </div>

        <div class="col-lg-4">
          <h6 class="text-gold font-serif mb-3">Firebase Hosted Platform</h6>
          <p class="text-white-50 small">
            Project: <strong class="text-white">fsd-ecommerce-13a6c</strong><br>
            Hosted Domain: <a href="https://fsd-ecommerce-13a6c.web.app" class="text-warning text-decoration-none">fsd-ecommerce-13a6c.web.app</a>
          </p>
          <div class="p-3 bg-secondary bg-opacity-25 rounded-3 border border-secondary">
            <small class="text-white d-block mb-1 fw-bold">Live GitHub Repository</small>
            <a href="https://github.com/darunraj0071/ecommmerce.git" target="_blank" class="text-gold small text-decoration-none">
              <i class="fab fa-github me-1"></i> github.com/darunraj0071/ecommmerce
            </a>
          </div>
        </div>
      </div>
      <hr class="border-secondary mt-4 mb-3">
      <div class="text-center text-white-50 small">
        &copy; 2026 DMSD Fashion. All rights reserved. Designed & Engineered for Excellence.
      </div>
    </div>
  </footer>

  <!-- Bootstrap JS -->
  <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/js/bootstrap.bundle.min.js"></script>

  <!-- Product Catalog JSON Data Embedded -->
  <script>
    const ALL_PRODUCTS = {json.dumps(products)};
    let currentDept = 'All';
    let cart = [];
    let upiInterval = null;

    // Initialize Page
    document.addEventListener('DOMContentLoaded', () => {{
      renderProducts(ALL_PRODUCTS);
      updateCounts();
    }});

    function updateCounts() {{
      const women = ALL_PRODUCTS.filter(p => p.department === "Women's Fashion").length;
      const men = ALL_PRODUCTS.filter(p => p.department === "Men's Fashion").length;
      const kids = ALL_PRODUCTS.filter(p => p.department === "Kids' Fashion").length;
      const footwear = ALL_PRODUCTS.filter(p => p.department === "Footwear & Accessories").length;
      
      document.getElementById('countAll').innerText = ALL_PRODUCTS.length;
      document.getElementById('countWomen').innerText = women;
      document.getElementById('countMen').innerText = men;
      document.getElementById('countKids').innerText = kids;
      document.getElementById('countFootwear').innerText = footwear;
    }}

    function setDepartment(dept, btnElement) {{
      currentDept = dept;
      document.querySelectorAll('.category-pill').forEach(btn => btn.classList.remove('active'));
      if (btnElement) {{
        btnElement.classList.add('active');
      }}
      filterProducts();
    }}

    function syncAndFilter(query) {{
      document.getElementById('searchInput').value = query;
      filterProducts();
    }}

    function filterProducts() {{
      const search = (document.getElementById('searchInput').value || '').toLowerCase().trim();
      const sort = document.getElementById('sortBy').value;

      let filtered = ALL_PRODUCTS.filter(p => {{
        const matchDept = (currentDept === 'All') || (p.department === currentDept);
        const matchSearch = (!search) || 
                            p.name.toLowerCase().includes(search) || 
                            p.category.toLowerCase().includes(search) ||
                            p.description.toLowerCase().includes(search) ||
                            (p.color && p.color.toLowerCase().includes(search)) ||
                            (p.fabric && p.fabric.toLowerCase().includes(search));
        return matchDept && matchSearch;
      }});

      // Sorting
      if (sort === 'price-asc') {{
        filtered.sort((a, b) => a.price - b.price);
      }} else if (sort === 'price-desc') {{
        filtered.sort((a, b) => b.price - a.price);
      }} else if (sort === 'stock') {{
        filtered = filtered.filter(p => p.stock > 0);
      }}

      renderProducts(filtered);
    }}

    function renderProducts(items) {{
      const grid = document.getElementById('productsGrid');
      const noMsg = document.getElementById('noProductsMsg');
      document.getElementById('visibleCount').innerText = items.length;

      if (items.length === 0) {{
        grid.innerHTML = '';
        noMsg.classList.remove('d-none');
        return;
      }}
      noMsg.classList.add('d-none');

      let html = '';
      items.forEach(p => {{
        const discount = Math.round(((p.mrp - p.price) / p.mrp) * 100);
        const inStock = p.stock > 0;
        const stockBadge = inStock ? 
          `<span class="badge bg-success badge-stock">In Stock (${{p.stock}})</span>` : 
          `<span class="badge bg-danger badge-stock">Sold Out</span>`;

        html += `
          <div class="col">
            <div class="product-card">
              <div class="card-img-wrapper" onclick="quickView(${{p.id}})" style="cursor: pointer;">
                <img src="${{p.image}}" alt="${{p.name}}" loading="lazy" onerror="this.src='images/logo.jpeg'">
                <span class="badge-dept">${{p.category}}</span>
                ${{stockBadge}}
              </div>
              <div class="p-3 d-flex flex-column flex-grow-1">
                <small class="text-muted mb-1">${{p.brand}}</small>
                <h6 class="fw-bold text-dark text-truncate mb-2" title="${{p.name}}" onclick="quickView(${{p.id}})" style="cursor: pointer;">
                  ${{p.name}}
                </h6>
                <div class="d-flex align-items-baseline gap-2 mb-3">
                  <span class="fs-5 fw-bold text-navy">₹${{p.price.toLocaleString('en-IN')}}</span>
                  <span class="text-decoration-line-through text-muted small">₹${{p.mrp.toLocaleString('en-IN')}}</span>
                  <span class="badge bg-warning text-dark small">${{discount}}% OFF</span>
                </div>
                <div class="mt-auto d-grid gap-2">
                  <button class="btn btn-outline-dark btn-sm rounded-pill" onclick="addToCart(${{p.id}})">
                    <i class="fas fa-shopping-bag me-1"></i> Add to Bag
                  </button>
                  <button class="btn btn-gold btn-sm rounded-pill" onclick="buyNow(${{p.id}})">
                    <i class="fas fa-bolt me-1"></i> Buy Now
                  </button>
                </div>
              </div>
            </div>
          </div>
        `;
      }});
      grid.innerHTML = html;
    }}

    function quickView(id) {{
      const p = ALL_PRODUCTS.find(x => x.id === id);
      if (!p) return;

      const discount = Math.round(((p.mrp - p.price) / p.mrp) * 100);
      const content = `
        <div class="row g-0">
          <div class="col-md-6 bg-light text-center p-3">
            <img src="${{p.image}}" alt="${{p.name}}" class="img-fluid rounded-3 shadow-sm" style="max-height: 440px; object-fit: cover;">
          </div>
          <div class="col-md-6 p-4 d-flex flex-column justify-content-between">
            <div>
              <div class="d-flex justify-content-between align-items-start mb-2">
                <span class="badge bg-navy text-gold">${{p.department}}</span>
                <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
              </div>
              <h4 class="font-serif fw-bold text-dark mb-1">${{p.name}}</h4>
              <p class="text-muted small mb-2"><i class="fas fa-tag text-gold me-1"></i> ${{p.category}} | Brand: ${{p.brand}}</p>
              
              <div class="d-flex align-items-baseline gap-3 my-3">
                <span class="display-6 fw-bold text-navy">₹${{p.price.toLocaleString('en-IN')}}</span>
                <span class="fs-5 text-decoration-line-through text-muted">₹${{p.mrp.toLocaleString('en-IN')}}</span>
                <span class="badge bg-warning text-dark">${{discount}}% SAVING</span>
              </div>

              <div class="p-3 bg-light rounded-3 mb-3 small">
                <div class="row">
                  <div class="col-6 mb-1"><strong>Fabric:</strong> ${{p.fabric}}</div>
                  <div class="col-6 mb-1"><strong>Color:</strong> ${{p.color}}</div>
                  <div class="col-6"><strong>Stock:</strong> ${{p.stock}} units</div>
                  <div class="col-6"><strong>Delivery:</strong> Delhivery Air (2-3 Days)</div>
                </div>
              </div>

              <p class="text-secondary small mb-3">${{p.description}}</p>
            </div>

            <div class="d-grid gap-2">
              <button class="btn btn-gold btn-lg rounded-pill" onclick="addToCart(${{p.id}}); bootstrap.Modal.getInstance(document.getElementById('quickViewModal')).hide();">
                <i class="fas fa-shopping-bag me-2"></i> Add to Shopping Bag
              </button>
            </div>
          </div>
        </div>
      `;
      document.getElementById('quickViewContent').innerHTML = content;
      new bootstrap.Modal(document.getElementById('quickViewModal')).show();
    }}

    // Cart Functions
    function toggleCart() {{
      const drawer = document.getElementById('cartDrawer');
      const overlay = document.getElementById('cartOverlay');
      drawer.classList.toggle('open');
      overlay.classList.toggle('open');
    }}

    function addToCart(id) {{
      const item = ALL_PRODUCTS.find(p => p.id === id);
      if (!item) return;

      const existing = cart.find(x => x.id === id);
      if (existing) {{
        existing.qty += 1;
      }} else {{
        cart.push({{ ...item, qty: 1 }});
      }}
      updateCartUI();
      toggleCart();
    }}

    function buyNow(id) {{
      addToCart(id);
      openRazorpayCheckout();
    }}

    function updateCartUI() {{
      const list = document.getElementById('cartItemsList');
      const badge = document.getElementById('cartBadge');
      const totalCount = cart.reduce((acc, i) => acc + i.qty, 0);
      badge.innerText = totalCount;

      if (cart.length === 0) {{
        list.innerHTML = `
          <div class="text-center py-5 text-muted">
            <i class="fas fa-shopping-bag fa-3x mb-3 text-secondary"></i>
            <p>Your shopping bag is empty</p>
          </div>
        `;
        document.getElementById('cartSubtotal').innerText = '₹0';
        document.getElementById('cartTotal').innerText = '₹0';
        return;
      }}

      let subtotal = 0;
      let html = '';
      cart.forEach(item => {{
        const itemTotal = item.price * item.qty;
        subtotal += itemTotal;
        html += `
          <div class="d-flex gap-3 align-items-center mb-3 pb-3 border-bottom">
            <img src="${{item.image}}" alt="${{item.name}}" style="width: 60px; height: 60px; object-fit: cover;" class="rounded border">
            <div class="flex-grow-1">
              <h6 class="mb-0 text-truncate text-dark" style="max-width: 180px;">${{item.name}}</h6>
              <div class="text-gold fw-bold small">₹${{item.price.toLocaleString('en-IN')}}</div>
              <div class="d-flex align-items-center gap-2 mt-1">
                <button class="btn btn-outline-secondary btn-sm py-0 px-2" onclick="changeQty(${{item.id}}, -1)">-</button>
                <span class="small fw-bold">${{item.qty}}</span>
                <button class="btn btn-outline-secondary btn-sm py-0 px-2" onclick="changeQty(${{item.id}}, 1)">+</button>
              </div>
            </div>
            <button class="btn btn-link text-danger p-0" onclick="removeFromCart(${{item.id}})">
              <i class="fas fa-trash-alt"></i>
            </button>
          </div>
        `;
      }});

      list.innerHTML = html;
      document.getElementById('cartSubtotal').innerText = '₹' + subtotal.toLocaleString('en-IN');
      document.getElementById('cartTotal').innerText = '₹' + subtotal.toLocaleString('en-IN');
    }}

    function changeQty(id, delta) {{
      const item = cart.find(x => x.id === id);
      if (!item) return;
      item.qty += delta;
      if (item.qty <= 0) {{
        removeFromCart(id);
      }} else {{
        updateCartUI();
      }}
    }}

    function removeFromCart(id) {{
      cart = cart.filter(x => x.id !== id);
      updateCartUI();
    }}

    // Razorpay Dynamic UPI Checkout
    function openRazorpayCheckout() {{
      const subtotal = cart.reduce((acc, i) => acc + (i.price * i.qty), 0);
      if (subtotal === 0) {{
        alert('Your shopping bag is empty. Please add items to checkout.');
        return;
      }}

      // Close drawer if open
      const drawer = document.getElementById('cartDrawer');
      if (drawer.classList.contains('open')) {{
        toggleCart();
      }}

      document.getElementById('upiModalAmount').innerText = '₹' + subtotal.toLocaleString('en-IN');
      
      // Dynamic UPI QR code via qrserver API
      const upiUrl = `upi://pay?pa=darunraj365@oksbi&pn=DMSD%20Fashion&am=${{subtotal}}&cu=INR&tn=DMSD%20Couture%20Order`;
      const qrApi = `https://api.qrserver.com/v1/create-qr-code/?size=200x200&data=${{encodeURIComponent(upiUrl)}}`;
      document.getElementById('upiQrImage').src = qrApi;

      // Start 5-minute timer
      let timeLeft = 300;
      clearInterval(upiInterval);
      upiInterval = setInterval(() => {{
        timeLeft--;
        if (timeLeft <= 0) {{
          clearInterval(upiInterval);
          document.getElementById('upiTimer').innerText = '00:00 (Expired)';
        }} else {{
          const m = String(Math.floor(timeLeft / 60)).padStart(2, '0');
          const s = String(timeLeft % 60).padStart(2, '0');
          document.getElementById('upiTimer').innerText = `${{m}}:${{s}}`;
        }}
      }}, 1000);

      new bootstrap.Modal(document.getElementById('razorpayModal')).show();
    }}

    function completePaymentSimulation() {{
      clearInterval(upiInterval);
      bootstrap.Modal.getInstance(document.getElementById('razorpayModal')).hide();

      const totalVal = document.getElementById('cartTotal').innerText;
      document.getElementById('smsPreviewText').innerText = 
        `Dear Customer, your DMSD order for ${{totalVal}} is confirmed! Delhivery Express Air Cargo AWB: DEL-DMSD-84920412. Track live on DMSD Fashion.`;

      // Clear cart
      cart = [];
      updateCartUI();

      setTimeout(() => {{
        new bootstrap.Modal(document.getElementById('orderSuccessModal')).show();
      }}, 400);
    }}
  </script>
</body>
</html>
'''

with open('PUBLIC/index.html', 'w', encoding='utf-8') as f:
    f.write(html_content)

print("Generated full luxury DMSD Fashion web app into PUBLIC/index.html")
