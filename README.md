# DMSD Fashion | Multi-Vendor Fashion E-Commerce & Inventory Management Platform
**MCA Full-Stack Capstone Project**

---

## 1. Project Overview & Architecture
**DMSD Fashion** is an enterprise-grade multi-vendor fashion marketplace and synchronized inventory management platform built with Python and Django. It connects independent boutique designers, master handloom weavers, and apparel manufacturers directly with fashion shoppers across India.

### Key Architectural Highlights:
- **Zero Frontend Framework Bloat**: Clean, high-performance server-rendered Django Templates with Vanilla JavaScript and Bootstrap 5.
- **Session-Controlled Intro Video Animation**: Seamless single-session playback of user-provided intro animation (`INTRO.mp4`) with brand logo watermark (`LOGO.jpeg`).
- **Multi-Vendor Isolation**: When an order contains dresses from multiple sellers, fulfillment items (`OrderItem`) are isolated seller-wise so each boutique dispatches only their respective garments.
- **Dual Payment Engine**: Integrated **Razorpay Sandbox / Test Gateway** (with HMAC-SHA256 server signature verification) and **Cash on Delivery (COD)**.
- **Transactional Inventory Engine**: Prevents overselling using atomic database transactions; automatically restores stock upon eligible order cancellations.
- **Live Products Ingestion**: Integrated with Free Products API (`dummyjson.com/products/category/womens-dresses`) and curated Indian & Western couture catalogs.

---

## 2. Technology Stack
| Layer | Technologies Used |
|---|---|
| **Backend** | Python 3.13+, Django 6.1+, Django REST Framework |
| **Frontend** | HTML5, CSS3, Vanilla JavaScript, Bootstrap 5.3, Bootstrap Icons |
| **Database** | SQLite 3 with atomic transaction locks |
| **Payment Gateway** | Razorpay Test Mode / Sandbox + Cash on Delivery (COD) |
| **Security** | CSRF Protection, PBKDF2 Password Hashing, RBAC Decorators |
| **Typography & Styling** | Google Fonts (*Playfair Display* & *Plus Jakarta Sans*), Obsidian & Champagne Palette |

---

## 3. Database ER Diagram & Schema Design

```mermaid
erDiagram
    User ||--o{ Order : places
    User ||--o| BuyerProfile : has
    User ||--o| SellerProfile : has
    User ||--o{ Address : saves
    User ||--o{ Product : sells
    User ||--o| Cart : owns
    User ||--o{ Wishlist : maintains
    User ||--o{ Review : writes

    Category ||--o{ Category : parent_sub
    Category ||--o{ Product : categorizes

    Product ||--o{ ProductImage : contains
    Product ||--o{ ProductVariant : offers
    Product ||--o{ OrderItem : ordered_in
    Product ||--o{ CartItem : added_in
    Product ||--o{ InventoryHistory : logs
    Product ||--o{ Review : reviewed_by

    Cart ||--o{ CartItem : contains
    Order ||--o{ OrderItem : includes
    Order ||--o| Payment : verified_by
```

---

## 4. Default Demo Credentials & Roles

| Role | Username | Password | Email | Access Scope |
|---|---|---|---|---|
| **Platform Admin** | `admin` | `AdminPassword@123` | `admin@dmsdfashion.com` | Full Control Center, Seller Approvals, Product Moderation |
| **Verified Seller** | `meera_silks` | `SellerPassword@123` | `contact@meerasilks.com` | Boutique Dashboard, Saree & Kurti Catalog, Dispatch Orders |
| **Verified Seller** | `royal_loom` | `SellerPassword@123` | `hello@royalloom.com` | Western & Menswear Catalog, Inventory Restock |
| **Verified Buyer** | `testbuyer` | `Password@123` | `buyer@example.com` | Shopping Bag, Saved Addresses, Order Tracking, Wishlist |

---

## 5. Quick Installation & Setup Instructions

### Prerequisites:
- Python 3.10+ installed
- Git (optional)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Database Initialization & Migrations
```bash
python manage.py makemigrations accounts categories products cart orders payments inventory reviews
python manage.py migrate
```

### Step 3: Seed Fashion Categories, Free API Apparel, and Sellers
```bash
python manage.py seed_fashion_data
```

### Step 4: Run the Development Server
```bash
python manage.py runserver
```
Visit `http://127.0.0.1:8000/` in your browser.

---

## 6. Razorpay Test Mode Configuration
The platform has already been wired with your active test keys in `.env`:
```ini
RAZORPAY_KEY_ID=rzp_test_U55j34Y6ATwLGk
RAZORPAY_KEY_SECRET=qfBU43k32uONFWDqmkJ5CVrX
RAZORPAY_CURRENCY=INR
```
*Note: If no internet connection is present during college lab presentations, the platform automatically presents the built-in **Razorpay Sandbox Simulator** so test orders can be demonstrated offline with zero disruption.*

---

## 7. 24-Point Comprehensive Testing Verification Report

Execute the test suite at any time via:
```bash
python tests_all_modules.py
```

### Test Suite Execution Output:
```text
======================================================================
STARTING 24-POINT MCA CAPSTONE FULL-STACK VERIFICATION SUITE
======================================================================
1. Buyer Registration                                   -> PASS [OK]
2. Buyer Login                                          -> PASS [OK]
3. Seller Registration (Pending Approval)               -> PASS [OK]
4. Seller Admin Approval Workflow                       -> PASS [OK]
5. Seller Login                                         -> PASS [OK]
6. Product Creation by Seller                           -> PASS [OK]
7. Multiple Image Upload & Gallery                      -> PASS [OK]
8. Image Accuracy & Resolution Validation               -> PASS [OK]
9. Dedicated Product Details View                       -> PASS [OK]
10. Search & Filter Multi-Facet Engine                  -> PASS [OK]
11. Size & Colour Variant Engine                        -> PASS [OK]
12. Wishlist Toggle & Storage                           -> PASS [OK]
13. Shopping Cart (Add / Qty / Subtotal)                -> PASS [OK]
14. Multi-Step Checkout Page                            -> PASS [OK]
15. Razorpay Verified Payment Processing                -> PASS [OK]
16. Payment Tampering Rejection & Failure Handling      -> PASS [OK]
17. Cash on Delivery (COD) Execution                    -> PASS [OK]
18. Transactional Inventory Stock Deduction             -> PASS [OK]
19. Automated Low-Stock Alert System                    -> PASS [OK]
20. Seller Order Fulfillment & Dispatch                 -> PASS [OK]
21. Buyer Visual Order Tracking Timeline                -> PASS [OK]
22. Platform Admin Dashboard & Oversight                -> PASS [OK]
23. Role-Based Authorization & Data Isolation           -> PASS [OK]
24. Mobile & Desktop Responsive Design                  -> PASS [OK]
======================================================================
TOTAL TESTS: 24 | ALL PASSED: True
======================================================================
```

---

## 8. College Viva & Technical Defense Guide

### Q1: How is the Intro Animation prevented from replaying on every click?
**Answer**: Using Django's session framework. When a visitor lands on the homepage, `config.context_processors.platform_context` checks `request.session.get('intro_shown')`. If absent, the animation plays. Upon video conclusion or skip, an asynchronous `fetch('/set-intro-seen/')` POST sets `request.session['intro_shown'] = True`. Subsequent navigation requests omit the video overlay completely.

### Q2: How does the platform prevent overselling and negative inventory?
**Answer**: All inventory deductions take place inside `django.db.transaction.atomic()` blocks. Stock is decremented **only** after confirmed COD order creation or server-side verification of Razorpay HMAC-SHA256 signatures. If an order is cancelled while in `CONFIRMED` or `PENDING` status, stock is atomically incremented back and an `InventoryHistory` audit entry (`CANCEL_RETURN`) is logged. Once an order reaches `SHIPPED`, cancellations are disallowed.

### Q3: How is multi-vendor order fulfillment handled?
**Answer**: The cart allows buyers to bundle dresses from different sellers into one unified checkout with a single payment. On checkout, the platform creates one parent `Order` (`#VOG-XXXXXXXX`) and isolates individual `OrderItem` rows stamped with `seller=product.seller`. When a seller logs into `/orders/seller/orders/`, queries filter strictly by `seller=request.user`. Sellers cannot see or tamper with items belonging to competing boutiques.

### Q4: Why server-side pricing and payment verification?
**Answer**: Client-side prices or quantities can be manipulated via browser developer tools. In DMSD Fashion, subtotal, shipping fees (free above ₹999), and order totals are computed strictly on the Django backend using `DecimalField`. In Razorpay, the frontend never marks an order paid; only when Razorpay returns `razorpay_payment_id` and `razorpay_signature` does our server authenticate the HMAC-SHA256 hash before updating status and decrementing stock.
